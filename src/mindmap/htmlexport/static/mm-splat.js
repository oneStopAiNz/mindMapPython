/* MindMap viewer — Gaussian splat payloads: textures, CPU bucket sort and
 * the instanced draw. Twin of render/splatpack.py (texture layout),
 * render/splatsort.py (far-first order semantics) and app/viewport_splats.py
 * (_paint_splats per-node pass), so the viewer rasterises captures exactly
 * like the app: depth-tested, SRC_ALPHA blended, no depth write, coverage
 * written to the RT's second attachment for the SAO fade. */
(function () {
  'use strict';
  const MM = (window.MM = window.MM || {});

  /* ------------------------------- assets/culler.py (frustum planes) ---- */
  /* Six Gribb-Hartmann planes (a,b,c,d), normalized: left,right,bottom,top,
   * near,far from a row-major mathematical clip matrix. */
  function frustumPlanes(m) {
    const out = new Float64Array(24);
    for (let p = 0; p < 6; p++) {
      const which = p >> 1, sign = (p & 1) ? -1 : 1;   // r3 ± r(which)
      let ax = m[12] + sign * m[which * 4];
      let ay = m[13] + sign * m[which * 4 + 1];
      let az = m[14] + sign * m[which * 4 + 2];
      let aw = m[15] + sign * m[which * 4 + 3];
      const n = Math.hypot(ax, ay, az) || 1.0;
      out[p * 4] = ax / n; out[p * 4 + 1] = ay / n;
      out[p * 4 + 2] = az / n; out[p * 4 + 3] = aw / n;
    }
    return out;
  }

  /* conservative AABB test (crossing a plane counts as visible) */
  function aabbVisible(center, half, planes) {
    for (let p = 0; p < 6; p++) {
      const ax = planes[p * 4], ay = planes[p * 4 + 1], az = planes[p * 4 + 2];
      const d = center[0] * ax + center[1] * ay + center[2] * az + planes[p * 4 + 3];
      const ext = Math.abs(half[0]) * Math.abs(ax) +
                  Math.abs(half[1]) * Math.abs(ay) +
                  Math.abs(half[2]) * Math.abs(az);
      if (d < -ext) return false;
    }
    return true;
  }

  /* ---------------------------------- render/splatsort.py (CPU buckets) -- */
  /* view-space depth of a node centroid, same sign convention as
   * sort_depths: -(row2 of view) dot world. */
  function sortDepth(center, view) {
    const d = -(center[0] * view[8] + center[1] * view[9] +
                center[2] * view[10] + view[11]);
    return isFinite(d) ? d : -1.0;
  }

  /* allclose gate: re-sort only when the viewProj actually changed */
  function resortNeeded(vpNow, vpPrev) {
    if (!vpPrev) return true;
    const rtol = 1e-4, atol = 1e-3;
    for (let i = 0; i < 16; i++) {
      if (Math.abs(vpNow[i] - vpPrev[i]) > atol + rtol * Math.abs(vpPrev[i])) {
        return true;
      }
    }
    return false;
  }

  /* growable scratch (one per tab, survives payloads) */
  let sDepth = new Float64Array(0);
  let sKeys = new Uint16Array(0);
  let sBucket = new Int32Array(0);
  const COUNTS = new Int32Array(65536);

  /* Far-first u32 permutation of every splat in `core` (packed f32 x4:
   * center.xyz|alpha) under model/view — the exact port of
   * sort_order(sort_depths(centers, M, V)): quantize to uint16 buckets,
   * stable counting sort, reverse. ~2-5 ms per 1M splats on a laptop core. */
  function bucketOrder(core, n, model, view, out) {
    if (sDepth.length < n) sDepth = new Float64Array(n);
    if (sKeys.length < n) sKeys = new Uint16Array(n);
    const dep = sDepth, keys = sKeys;
    const m = model, v = view;
    let hi = 0;
    for (let i = 0; i < n; i++) {
      const x = core[i * 4], y = core[i * 4 + 1], z = core[i * 4 + 2];
      const wx = m[0] * x + m[1] * y + m[2] * z + m[3];
      const wy = m[4] * x + m[5] * y + m[6] * z + m[7];
      const wz = m[8] * x + m[9] * y + m[10] * z + m[11];
      let d = -(wx * v[8] + wy * v[9] + wz * v[10] + v[11]);
      if (!isFinite(d)) d = -1.0;              // sort_depths non-finite rule
      d = d > 0 ? d : 0;                       // behind camera clamps to bucket 0
      dep[i] = d;
      hi = d > hi ? d : hi;
    }
    if (hi <= 0) { for (let i = 0; i < n; i++) out[i] = i; return; }
    const scale = 65535.0 / hi;                // np.clip(...).astype("u2") == |0
    COUNTS.fill(0);
    for (let i = 0; i < n; i++) {
      const k = Math.min(65535, dep[i] * scale) | 0;
      keys[i] = k; COUNTS[k]++;
    }
    if (sBucket.length < 65536) sBucket = new Int32Array(65536);
    let acc = 0;
    for (let b = 0; b < 65536; b++) {
      const c = COUNTS[b]; sBucket[b] = acc; acc += c;
    }
    // ascending (near..far) counting order reversed on write == argsort[::-1]
    for (let i = 0; i < n; i++) out[n - 1 - sBucket[keys[i]]++] = i;
  }

  /* -------------------------------- render/splatgpu.py (GPU resources) -- */
  class SplatPayload {
    constructor(app, sha) {
      const gl = app.gl, g = gl.gl, bin = app.bin;
      const meta = app.meta.payloads[sha];
      this.n = meta.n | 0;
      this.hasSh = !!meta.hasSh;
      this.wCore = meta.wCore; this.wShape = meta.wShape;
      this.wSh = this.hasSh ? meta.wSh : 1;   // never fetched without SH
      const hCore = Math.max(Math.ceil(this.n / this.wCore), 1);
      const hShape = Math.max(Math.ceil(this.n * 3 / this.wShape), 1);
      const hSh = this.hasSh
        ? Math.max(Math.ceil(this.n * 16 / this.wSh), 1) : 1;
      /* exported arrays are the exact RGBA32F/RGBA16F texel streams; pad the
       * rounded-up tile rows (filler texels are never fetched) */
      this.centers = bin.floats(meta.core);
      const core = MM.GL.padTexels(this.centers, this.wCore * hCore * 4, false);
      this.texCore = gl.floatTex(core, this.wCore, hCore, g.RGBA32F, g.FLOAT);
      const shape = MM.GL.padTexels(bin.halves(meta.shape),
                                    this.wShape * hShape * 4, true);
      /* keep the CPU streams: the walk-mode splat pivot (viewport_splat_pick
       * twin below) ray-tests individual Gaussians from core centers+alpha
       * and the shape halfs (quat | scale) */
      this.shapeBits = shape;
      this._scales = null;
      /* HARD bbox (full data extent) from the export meta, payload frame —
       * the click cull must not use the robust node box (it drops the drawn
       * outlier halo: the piazzo lesson). Null on older exports. */
      this.bboxMin = meta.bboxMin || null;
      this.bboxMax = meta.bboxMax || null;
      this.texShape = gl.floatTex(shape, this.wShape, hShape,
                                  g.RGBA16F, g.HALF_FLOAT);
      const sh = this.hasSh
        ? MM.GL.padTexels(bin.halves(meta.sh), this.wSh * hSh * 4, true)
        : new Uint16Array(4);
      this.texSh = gl.floatTex(sh, this.wSh, hSh, g.RGBA16F, g.HALF_FLOAT);
      this.order = new Uint32Array(this.n);
      for (let i = 0; i < this.n; i++) this.order[i] = i;
      this.orderBuf = gl.dynamicBuffer(this.order);
      const corners = gl.buffer(new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]));
      this.vao = gl.vao(app.progs.splat,
                        { in_corner: [corners, 2], in_ord: [this.orderBuf, 1] },
                        null, { in_ord: { type: g.INT, divisor: 1 } });
      // g.INT (signed) not UNSIGNED_INT: the shader declares `in int in_ord`
      // and ANGLE rejects a signedness mismatch at draw time (INVALID_OPERATION
      // "vertex shader input type does not match") — the app binds "i4" too.
      this._lastMvp = null;
      this._owner = null;
    }

    /* re-sort + upload when the camera moved for THIS node, or when another
     * node sharing this capture last wrote the order buffer (the app's
     * _last_owner rule: several nodes -> one SplatGpu) */
    ensureOrder(app, uid, mvp, view, model) {
      if (!resortNeeded(mvp, this._lastMvp) && this._owner === uid) return;
      bucketOrder(this.centers, this.n, model, view, this.order);
      app.gl.subData(this.orderBuf, this.order);
      this._lastMvp = new Float32Array(mvp);
      this._owner = uid;
    }

    draw(app, view, mvp, model, wpx, hpx, focal, camPos, maxRadius, tone = null) {
      const gl = app.gl, g = gl.gl, P = app.progs.splat;
      const W = app.meta.style.world;
      gl.setM4(P, 'u_model', model);
      gl.setM4(P, 'u_view', view);
      gl.setM4(P, 'u_viewproj', mvp);
      gl.set2(P, 'u_viewport', [wpx, hpx]);
      gl.set2(P, 'u_focal', [focal, focal]);
      gl.set3(P, 'u_cam_pos', [camPos[0], camPos[1], camPos[2]]);
      gl.set1i(P, 'u_w_core', this.wCore);
      gl.set1i(P, 'u_w_shape', this.wShape);
      gl.set1i(P, 'u_w_sh', this.wSh);
      gl.set1i(P, 'u_has_sh', this.hasSh ? 1 : 0);
      gl.set1f(P, 'u_alpha_cut', 0.008);
      gl.set1f(P, 'u_max_radius', maxRadius);
      gl.set4(P, 'u_tone', tone || [1, 1, 1, 1]);   // tone popup (b)
      gl.set3(P, 'uFogColor', W.fogColor);
      gl.set1f(P, 'uFogDensity', W.fogDensity);
      gl.set1f(P, 'u_fog_off', 0.0);        // the viewer exports fog ON
      gl.set1i(P, 'u_tex_core', 0);
      gl.set1i(P, 'u_tex_shape', 1);
      gl.set1i(P, 'u_tex_sh', 2);
      g.activeTexture(g.TEXTURE0); g.bindTexture(g.TEXTURE_2D, this.texCore);
      g.activeTexture(g.TEXTURE1); g.bindTexture(g.TEXTURE_2D, this.texShape);
      g.activeTexture(g.TEXTURE2); g.bindTexture(g.TEXTURE_2D, this.texSh);
      gl.drawInstanced(this.vao, g.TRIANGLE_STRIP, 4, this.n);
      g.activeTexture(g.TEXTURE0);
    }
  }

  /* -------- app/viewport_splat_pick.py (per-Gaussian ray scan + normals) ---
   * Click-only cost model (app parity): scan the CPU centres of the visible
   * splat payloads, volume-equivalent sigma radius (NOT the max axis — grazing
   * needles must not grab), pick-time alpha floor far above the 0.008 draw cut
   * (invisible floaters must not steal hits), and within the front-shell band
   * the splat CENTRE most under the ray wins. */
  const PICK_SIGMA = 2.0;
  const PICK_PX_TOL = 4.0;
  const SPLAT_PICK_ALPHA = 0.25;
  const PICK_TOPK = 6;
  const PICK_BAND_FRAC = 0.06;
  const PICK_BAND_PX = 8.0;
  const SPLAT_NEAR = 0.05;         // viewport_splats.py view-depth gate

  /* IEEE-754 binary16 -> number (quaternion/scale halfs live in shapeBits) */
  function f16(bits) {
    const s = (bits & 0x8000) ? -1 : 1;
    const e = (bits >> 10) & 0x1f, m = bits & 0x3ff;
    if (e === 0) return s * m * Math.pow(2, -24);
    if (e === 31) return m ? NaN : s * Infinity;
    return s * (1 + m / 1024) * Math.pow(2, e - 15);
  }

  function ensureScales(pg) {
    if (!pg._scales) {
      const s = new Float32Array(pg.n * 3), b = pg.shapeBits;
      for (let i = 0; i < pg.n; i++) {
        const q = i * 12;                       // quat(4) | scale.xyz+pad | rgb+pad
        s[i * 3] = f16(b[q + 4]); s[i * 3 + 1] = f16(b[q + 5]);
        s[i * 3 + 2] = f16(b[q + 6]);
      }
      pg._scales = s;
    }
    return pg._scales;
  }

  function pickBand(tmin, focal) {
    return Math.max(PICK_BAND_FRAC * tmin, PICK_BAND_PX * tmin / Math.max(focal, 1e-6));
  }

  /* splat_ray_hits twin: best-first [(t, idx, point, perp)] of one payload. */
  function rayHits(pg, model, o, d, focal) {
    const m = model, core = pg.centers, n = pg.n;
    // |A| columns: u_k = sum_j s_j * |A[j][k]| (world semi-axes)
    const a0 = Math.abs(m[0]), a1 = Math.abs(m[1]), a2 = Math.abs(m[2]);
    const a3 = Math.abs(m[4]), a4 = Math.abs(m[5]), a5 = Math.abs(m[6]);
    const a6 = Math.abs(m[8]), a7 = Math.abs(m[9]), a8 = Math.abs(m[10]);
    const scales = ensureScales(pg);
    const cands = [];
    for (let i = 0; i < n; i++) {
      const al = core[i * 4 + 3];
      if (al <= SPLAT_PICK_ALPHA) continue;     // gossamer floaters excluded
      const x = core[i * 4], y = core[i * 4 + 1], z = core[i * 4 + 2];
      const wx = m[0] * x + m[1] * y + m[2] * z + m[3];
      const wy = m[4] * x + m[5] * y + m[6] * z + m[7];
      const wz = m[8] * x + m[9] * y + m[10] * z + m[11];
      const vx = wx - o[0], vy = wy - o[1], vz = wz - o[2];
      const along = vx * d[0] + vy * d[1] + vz * d[2];
      if (along <= SPLAT_NEAR) continue;
      const perp2 = Math.max(vx * vx + vy * vy + vz * vz - along * along, 0.0);
      const j = i * 3;
      const u0 = Math.max(scales[j] * a0 + scales[j + 1] * a3 + scales[j + 2] * a6, 1e-12);
      const u1 = Math.max(scales[j] * a1 + scales[j + 1] * a4 + scales[j + 2] * a7, 1e-12);
      const u2 = Math.max(scales[j] * a2 + scales[j + 1] * a5 + scales[j + 2] * a8, 1e-12);
      const r = PICK_SIGMA * Math.cbrt(u0 * u1 * u2);
      const tol = Math.max(r, PICK_PX_TOL * along / Math.max(focal, 1e-6));
      if (perp2 <= tol * tol) cands.push([along, perp2, i, wx, wy, wz]);
    }
    if (!cands.length) return [];
    let tmin = Infinity;
    for (const c of cands) if (c[0] < tmin) tmin = c[0];
    const band = tmin + pickBand(tmin, focal);
    const pool = cands.filter((c) => c[0] <= band);
    pool.sort((p, q) => (p[1] - q[1]) || (p[0] - q[0]));   // centred, then near
    return pool.slice(0, PICK_TOPK).map(
      (c) => [c[0], c[2], [c[3], c[4], c[5]], Math.sqrt(c[1])]);
  }

  /* splat_face_normal twin: the thin covariance axis of the picked splat in
   * world space — the flat-3DGS facet the user sees. Puffy blobs / needles
   * return null (same 0.5·max / 0.6·max disc gates as the app). */
  function faceNormal(pg, model, idx) {
    if (idx == null || idx >= pg.n) return null;
    const b = pg.shapeBits, q = idx * 12;
    const qw = f16(b[q]), qx = f16(b[q + 1]), qy = f16(b[q + 2]), qz = f16(b[q + 3]);
    const s = ensureScales(pg);
    const sv = [Math.abs(s[idx * 3]), Math.abs(s[idx * 3 + 1]), Math.abs(s[idx * 3 + 2])];
    const srt = sv.slice().sort((a, c) => a - c);
    if (!(srt[0] <= 0.5 * srt[2] && srt[1] >= 0.6 * srt[2])) return null;
    const L = Math.hypot(qw, qx, qy, qz);
    if (L < 1e-9) return null;
    const w = qw / L, x = qx / L, y = qy / L, z = qz / L;
    const ai = sv[0] <= sv[1] && sv[0] <= sv[2] ? 0 : (sv[1] <= sv[2] ? 1 : 2);
    const e = ai === 0 ? [1, 0, 0] : (ai === 1 ? [0, 1, 0] : [0, 0, 1]);
    // qrot_wxyz: v' = v + 2w(qv × v) + 2 qv × (qv × v)
    const c1 = [x * e[2] - z * e[1], z * e[0] - x * e[2], x * e[1] - y * e[0]];
    const c2 = [x * c1[2] - z * c1[1], z * c1[0] - x * c1[2], x * c1[1] - y * c1[0]];
    const rv = [e[0] + 2 * w * c1[0] + 2 * c2[0],
                e[1] + 2 * w * c1[1] + 2 * c2[1],
                e[2] + 2 * w * c1[2] + 2 * c2[2]];
    const m = model;
    const nx = m[0] * rv[0] + m[1] * rv[1] + m[2] * rv[2];
    const ny = m[4] * rv[0] + m[5] * rv[1] + m[6] * rv[2];
    const nz = m[8] * rv[0] + m[9] * rv[1] + m[10] * rv[2];
    const nl = Math.hypot(nx, ny, nz);
    return nl > 1e-9 ? [nx / nl, ny / nl, nz / nl] : null;
  }

  /* SplatPickMixin.pick_splat twin: cross-payload merge applies the SAME
   * front-shell band + centring; the normal comes back flipped to the camera
   * side. `entries` = model.splats records ({model, pg, center, half});
   * culling uses the payload's HARD bbox when the export carried one (the
   * robust node box drops the outlier halo the app still lets you click). */
  function pickSplat(entries, o, d, focal) {
    const found = [];
    for (const a of entries) {
      const pg = a.pg;
      if (!pg || !pg.centers) continue;
      if (pg.bboxMin && pg.bboxMax) {
        // payload-local hard box -> world (viewport_splat_pick._splat_bbox_entry)
        if (!worldBoxHit(a, pg.bboxMin, pg.bboxMax, o, d)) continue;
      } else {
        // older export without bbox meta: conservative robust node box
        if (!isFinite(MM.pick.slabSpan(
              o, d, [a.center[0] - a.half[0], a.center[1] - a.half[1],
                     a.center[2] - a.half[2]],
              [a.center[0] + a.half[0], a.center[1] + a.half[1],
               a.center[2] + a.half[2]])[0])) continue;
      }
      for (const hit of rayHits(pg, a.model, o, d, focal)) {
        found.push([hit, a]);
      }
    }
    if (!found.length) return null;
    let tmin = Infinity;
    for (const f of found) if (f[0][0] < tmin) tmin = f[0][0];
    const band = tmin + pickBand(tmin, focal);
    let best = null;
    for (const f of found) {
      if (f[0][0] > band) continue;
      if (!best || (f[0][3] < best[0][3]) ||
          (f[0][3] === best[0][3] && f[0][0] < best[0][0])) best = f;
    }
    if (!best) return null;
    const [t, idx, point] = best[0];
    let n = faceNormal(best[1].pg, best[1].model, idx);
    if (n && (n[0] * (o[0] - point[0]) + n[1] * (o[1] - point[1]) +
              n[2] * (o[2] - point[2])) < 0) {
      n = [-n[0], -n[1], -n[2]];                 // two-sided: camera's side
    }
    return { t, idx, point, perp: best[0][3], normal: n, entry: best[1] };
  }

  /* SplatPickMixin._splat_front twin: which splat asset shows its surface
   * first under the ray; within one pick band the smaller asset wins. */
  function frontAsset(assets, o, d, focal) {
    const hits = [];
    let conclusive = true, front = Infinity;
    for (const a of assets) {
      const pg = a.pg;
      if (!pg || !pg.centers) { conclusive = false; continue; }
      if (pg.bboxMin && pg.bboxMax &&
          !worldBoxHit(a, pg.bboxMin, pg.bboxMax, o, d)) continue;
      let t = Infinity;
      for (const h of rayHits(pg, a.model, o, d, focal)) t = Math.min(t, h[0]);
      if (t < Infinity) hits.push([t, a]);
      front = Math.min(front, t);
    }
    let ref = null, vol = Infinity;
    for (const [t, a] of hits) {
      const v = a.half[0] * a.half[1] * a.half[2];
      if (t <= front + pickBand(front, focal) && v < vol) { ref = a; vol = v; }
    }
    return { ref, conclusive };
  }

  /* _splat_bbox_entry twin: transform the payload's LOCAL hard box to world
   * (A@mid+t, |A|@half) and slab-test it. */
  function worldBoxHit(a, mn, mx, o, d) {
    const m = a.model;
    const cx = (mn[0] + mx[0]) * 0.5, cy = (mn[1] + mx[1]) * 0.5,
          cz = (mn[2] + mx[2]) * 0.5;
    const hx = (mx[0] - mn[0]) * 0.5, hy = (mx[1] - mn[1]) * 0.5,
          hz = (mx[2] - mn[2]) * 0.5;
    const ax = [Math.abs(m[0]), Math.abs(m[1]), Math.abs(m[2])];
    const ay = [Math.abs(m[4]), Math.abs(m[5]), Math.abs(m[6])];
    const az = [Math.abs(m[8]), Math.abs(m[9]), Math.abs(m[10])];
    const wc = [m[0] * cx + m[1] * cy + m[2] * cz + m[3],
                m[4] * cx + m[5] * cy + m[6] * cz + m[7],
                m[8] * cx + m[9] * cy + m[10] * cz + m[11]];
    const wh = [ax[0] * hx + ay[0] * hy + az[0] * hz,
                ax[1] * hx + ay[1] * hy + az[1] * hz,
                ax[2] * hx + ay[2] * hy + az[2] * hz];
    return isFinite(MM.pick.slabSpan(
      o, d, [wc[0] - wh[0], wc[1] - wh[1], wc[2] - wh[2]],
      [wc[0] + wh[0], wc[1] + wh[1], wc[2] + wh[2]])[0]);
  }

  MM.splat = { SplatPayload, frustumPlanes, aabbVisible, sortDepth,
               resortNeeded, bucketOrder, rayHits, faceNormal, pickSplat, frontAsset,
               SPLAT_PICK_ALPHA, PICK_SIGMA };
})();

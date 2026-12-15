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

    draw(app, view, mvp, model, wpx, hpx, focal, camPos, maxRadius) {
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

  MM.splat = { SplatPayload, frustumPlanes, aabbVisible, sortDepth,
               resortNeeded, bucketOrder };
})();

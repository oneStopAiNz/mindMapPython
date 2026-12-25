/* MindMap viewer — ray picking (viewport_pick.py twin).
 * Nearest AABB hit across topics, filler cubes and ready assets wins; link
 * arrow anchors add a distance-scaled sphere around the curve midpoint.
 * Splat exception (mirrors the Python pick()): a splat's box only wins when
 * it fully occludes the nearest other hit — anything embedded in the box
 * (a topic or GLB asset intersecting the cluster) keeps the selection.
 * Splat vs splat: the front-most Gaussian surface wins, else a smaller box
 * beats the bigger one it overlaps (an object inside a captured room). */
(function () {
  'use strict';
  const MM = (window.MM = window.MM || {});
  const M = MM.math;

  /* viewport_pick._ray — inverse(proj @ view) through NDC */
  function ray(camera, style, x, y, w, h) {
    const proj = M.perspective(style.camera.fov, w / h,
                               style.camera.near, style.camera.far);
    const view = M.lookAt(camera.position(), camera.target);
    const mvp = M.mul(proj, view);
    const inv = M.invert(mvp);
    if (!inv) return null;
    const nx = x / w * 2 - 1, ny = 1 - y / h * 2;
    const p0 = M.mulV4(inv, [nx, ny, -1, 1]);
    const p1 = M.mulV4(inv, [nx, ny, 1, 1]);
    const o = [p0[0] / p0[3], p0[1] / p0[3], p0[2] / p0[3]];
    const q = [p1[0] / p1[3], p1[1] / p1[3], p1[2] / p1[3]];
    let d = [q[0] - o[0], q[1] - o[1], q[2] - o[2]];
    const n = Math.hypot(d[0], d[1], d[2]);
    if (n > 1e-12) d = [d[0] / n, d[1] / n, d[2] / n];
    return { o, d };
  }

  /* viewport_pick._slab_pair for one box -> [entry, exit]; entry Infinity =
   * miss, exit Infinity = the ray never leaves the box */
  function slabSpan(o, d, mn, mx) {
    let tmin = -Infinity, tmax = Infinity;
    for (let i = 0; i < 3; i++) {
      const di = d[i];
      if (Math.abs(di) < 1e-12) {
        if (!(mn[i] <= o[i] && o[i] <= mx[i])) return [Infinity, Infinity];
        continue;
      }
      let ta = (mn[i] - o[i]) / di, tb = (mx[i] - o[i]) / di;
      if (ta > tb) { const t = ta; ta = tb; tb = t; }
      tmin = Math.max(tmin, ta);
      tmax = Math.min(tmax, tb);
      if (tmax < Math.max(tmin, 0)) return [Infinity, Infinity];
    }
    return [Math.max(tmin, 0), tmax];
  }

  /* viewport_pick._slabs for one box -> entry t or Infinity */
  function slab(o, d, mn, mx) {
    return slabSpan(o, d, mn, mx)[0];
  }

  /* viewport_pick._ray_sphere */
  function raySphere(o, d, c, r) {
    const oc = [o[0] - c[0], o[1] - c[1], o[2] - c[2]];
    const b = oc[0] * d[0] + oc[1] * d[1] + oc[2] * d[2];
    const k = oc[0] * oc[0] + oc[1] * oc[1] + oc[2] * oc[2] - r * r;
    const disc = b * b - k;
    if (disc < 0) return Infinity;
    const s = Math.sqrt(disc);
    let t = -b - s;
    if (t >= 0) return t;
    t = -b + s;
    return t >= 0 ? t : Infinity;
  }

  function volume(a) { return a.half[0] * a.half[1] * a.half[2]; }

  /* viewport_pick._splat_box_winner */
  function splatBoxWinner(boxes) {
    let best = null;
    for (const b of boxes.slice().sort((p, q) => p.t0 - q.t0)) {
      if (!best || (b.t0 <= best.t1 && volume(b.ref) < volume(best.ref))) best = b;
    }
    return best.ref;
  }

  /* viewport_pick.pick -> {kind, ref, label} or null. `focal` (device px)
   * enables the per-Gaussian splat test, the app's precise=True. */
  function pick(scene, camera, style, x, y, w, h, linkHelpersVisible, focal) {
    const r = ray(camera, style, x, y, w, h);
    if (!r) return null;
    const o = r.o, d = r.d;
    let best = null, bestT = 1e18;

    for (const t of scene.topics) {
      if (t.locked) continue;   /* Edit > Lock Selected (Ctrl+K, §6.23):
                                 * painted but the ray skips it */
      const ctr = [t.pos[0], t.pos[1] + t.boxY, t.pos[2]];
      const half = [t.scale[0] / 2, t.scale[1] / 2, t.scale[2] / 2];
      const tn = slab(o, d,
                      [ctr[0] - half[0], ctr[1] - half[1], ctr[2] - half[2]],
                      [ctr[0] + half[0], ctr[1] + half[1], ctr[2] + half[2]]);
      if (tn < bestT) { bestT = tn; best = { kind: 'topic', ref: t }; }
    }
    for (let ci = 0; ci < scene.clusters.length; ci++) {
      const cubes = scene.clusters[ci].cubes;
      for (let j = 0; j < cubes.length; j++) {
        const q = cubes[j];
        const tn = slab(o, d,
                        [q[0] - q[6] / 2, q[1] - q[7] / 2, q[2] - q[8] / 2],
                        [q[0] + q[6] / 2, q[1] + q[7] / 2, q[2] + q[8] / 2]);
        if (tn < bestT) { bestT = tn; best = { kind: 'filler', ref: q, ci, j }; }
      }
    }
    let splats = [];           /* hit splat boxes: {ref, t0, t1} */
    for (const a of scene.assets) {
      if (a.locked) continue;  /* Edit > Lock Selected (Ctrl+K, §6.23): a locked
                                * GLB/splat is painted but the ray skips it, and
                                * a locked splat leaves the occlusion pool so
                                * entities inside it stay reachable (app parity) */
      const c = a.center, hn = a.half;
      const span = slabSpan(o, d,
                            [c[0] - hn[0], c[1] - hn[1], c[2] - hn[2]],
                            [c[0] + hn[0], c[1] + hn[1], c[2] + hn[2]]);
      if (a.kind === 'splat') {
        if (span[0] < 1e18) splats.push({ref: a, t0: span[0], t1: span[1]});
      } else if (span[0] < bestT) {
        bestT = span[0]; best = { kind: 'asset', ref: a };
      }
    }
    if (linkHelpersVisible) {
      const eye = camera.position();
      const tp = style.topic;
      for (const lk of scene.links) {
        const c = lk.anchor;
        const dist = Math.hypot(c[0] - eye[0], c[1] - eye[1], c[2] - eye[2]);
        const rad = tp.arrowPickRadius + tp.arrowPickFov * dist;
        const tn = raySphere(o, d, c, rad);
        if (tn < bestT) { bestT = tn; best = { kind: 'link', ref: lk }; }
      }
    }
    /* splat box wins only if it fully occludes the nearest other hit */
    splats = splats.filter((s) => !best || bestT > s.t1);
    if (!splats.length) return best;
    if (focal && MM.splat && (best || splats.length > 1)) {
      const front = MM.splat.frontAsset(splats.map((s) => s.ref), o, d, focal);
      if (front.ref) return { kind: 'asset', ref: front.ref };
      if (front.conclusive && best) return best;   /* seen through a gap */
    }
    return { kind: 'asset', ref: splatBoxWinner(splats) };
  }

  /* sel_center / sel_top_center (viewport_pick.py) */
  function selCenter(sel) {
    if (!sel) return null;
    const r = sel.ref;
    if (sel.kind === 'asset') return r.center;
    if (sel.kind === 'link') return r.anchor;
    if (sel.kind === 'filler') return [r[0], r[1], r[2]];
    return [r.pos[0], r.pos[1] + r.boxY, r.pos[2]];
  }

  function selTopCenter(sel) {
    const c = selCenter(sel);
    if (!c) return null;
    if (sel.kind === 'link') return c;
    const top = sel.kind === 'asset' ? sel.ref.half[1]
              : sel.kind === 'filler' ? sel.ref[7] / 2
              : sel.ref.scale[1] / 2;
    return [c[0], c[1] + top, c[2]];
  }

  MM.pick = { ray, pick, selCenter, selTopCenter, slabSpan, slab, raySphere };
})();

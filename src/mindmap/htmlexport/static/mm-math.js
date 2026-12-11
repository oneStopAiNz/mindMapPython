/* MindMap viewer — mat4/vec math mirroring src/mindmap/render/matrix.py.
 * Matrices are row-major "mathematical" arrays (clip = P * V * M * p), the
 * same layout numpy holds; uploads use transpose:true (the app's mb()). */
(function () {
  'use strict';
  const MM = (window.MM = window.MM || {});

  function m4() { return new Float32Array(16); }

  function mul(a, b) {                 // a @ b (row-major storage)
    const o = m4();
    for (let r = 0; r < 4; r++) {
      for (let c = 0; c < 4; c++) {
        o[r * 4 + c] = a[r * 4] * b[c] + a[r * 4 + 1] * b[4 + c] +
                       a[r * 4 + 2] * b[8 + c] + a[r * 4 + 3] * b[12 + c];
      }
    }
    return o;
  }

  /* matrix.perspective */
  function perspective(fovDeg, aspect, near, far) {
    const f = 1.0 / Math.tan((fovDeg * Math.PI / 180) / 2.0);
    const m = m4();
    m[0] = f / aspect; m[5] = f;
    m[10] = (far + near) / (near - far);
    m[11] = (2 * far * near) / (near - far);
    m[14] = -1.0;
    return m;
  }

  /* matrix.look_at */
  function lookAt(eye, center, up) {
    up = up || [0, 1, 0];
    let z = [eye[0] - center[0], eye[1] - center[1], eye[2] - center[2]];
    const zn = Math.hypot(z[0], z[1], z[2]);
    if (zn > 1e-9) z = [z[0] / zn, z[1] / zn, z[2] / zn];
    let x = [up[1] * z[2] - up[2] * z[1], up[2] * z[0] - up[0] * z[2],
             up[0] * z[1] - up[1] * z[0]];
    let xn = Math.hypot(x[0], x[1], x[2]);
    if (xn < 1e-6) { x = [1, 0, 0]; xn = 1; }
    x = [x[0] / xn, x[1] / xn, x[2] / xn];
    const y = [z[1] * x[2] - z[2] * x[1], z[2] * x[0] - z[0] * x[2],
               z[0] * x[1] - z[1] * x[0]];
    const m = m4();
    m[0] = x[0]; m[1] = x[1]; m[2] = x[2];
    m[3] = -(x[0] * eye[0] + x[1] * eye[1] + x[2] * eye[2]);
    m[4] = y[0]; m[5] = y[1]; m[6] = y[2];
    m[7] = -(y[0] * eye[0] + y[1] * eye[1] + y[2] * eye[2]);
    m[8] = z[0]; m[9] = z[1]; m[10] = z[2];
    m[11] = -(z[0] * eye[0] + z[1] * eye[1] + z[2] * eye[2]);
    m[15] = 1;
    return m;
  }

  /* matrix.trs — T @ Rz @ Ry @ Rx @ S, euler XYZ radians */
  function trs(position, rotation, scale) {
    position = position || [0, 0, 0];
    rotation = rotation || [0, 0, 0];
    scale = scale || [1, 1, 1];
    const rx = rotation[0], ry = rotation[1], rz = rotation[2];
    const cx = Math.cos(rx), sx = Math.sin(rx);
    const cy = Math.cos(ry), sy = Math.sin(ry);
    const cz = Math.cos(rz), sz = Math.sin(rz);
    // R = Rz @ Ry @ Rx  (row-major); row2 MUST be [-sy, sx*cy, cx*cy] so a
    // zero rotation yields the identity — the earlier swap zeroed the Z scale
    // and flattened every unrotated GLB.
    const r = [
      cy * cz, cz * sx * sy - sz * cx, cz * cx * sy + sz * sx,
      sz * cy, sz * sx * sy + cz * cx, sz * cx * sy - cz * sx,
      -sy, sx * cy, cx * cy,
    ];
    const m = m4();
    m[0] = r[0] * scale[0]; m[1] = r[1] * scale[1]; m[2] = r[2] * scale[2];
    m[4] = r[3] * scale[0]; m[5] = r[4] * scale[1]; m[6] = r[5] * scale[2];
    m[8] = r[6] * scale[0]; m[9] = r[7] * scale[1]; m[10] = r[8] * scale[2];
    m[3] = position[0]; m[7] = position[1]; m[11] = position[2]; m[15] = 1;
    return m;
  }

  /* general 4x4 inverse over row-major storage (Gauss-Jordan, no layout
   * tricks: matches np.linalg.inv of the same mathematical matrix) */
  function invert(src) {
    const a = new Float64Array(32);
    for (let r = 0; r < 4; r++) {
      for (let c = 0; c < 4; c++) a[r * 8 + c] = src[r * 4 + c];
      a[r * 8 + 4 + r] = 1;
    }
    for (let col = 0; col < 4; col++) {
      let piv = col;
      for (let r = col + 1; r < 4; r++) {
        if (Math.abs(a[r * 8 + col]) > Math.abs(a[piv * 8 + col])) piv = r;
      }
      const pv = a[piv * 8 + col];
      if (Math.abs(pv) < 1e-12) return null;
      if (piv !== col) {
        for (let c = 0; c < 8; c++) {
          const t = a[col * 8 + c]; a[col * 8 + c] = a[piv * 8 + c]; a[piv * 8 + c] = t;
        }
      }
      const d = a[col * 8 + col];
      for (let c = 0; c < 8; c++) a[col * 8 + c] /= d;
      for (let r = 0; r < 4; r++) {
        if (r === col) continue;
        const f = a[r * 8 + col];
        if (!f) continue;
        for (let c = 0; c < 8; c++) a[r * 8 + c] -= f * a[col * 8 + c];
      }
    }
    const out = m4();
    for (let r = 0; r < 4; r++)
      for (let c = 0; c < 4; c++) out[r * 4 + c] = a[r * 8 + 4 + c];
    return out;
  }

  function transformPoint(m, p) {   // row-major mathematical @ vec3 -> vec3
    const x = p[0], y = p[1], z = p[2];
    const w = (m[12] * x + m[13] * y + m[14] * z + m[15]) || 1;
    return [(m[0] * x + m[1] * y + m[2] * z + m[3]) / w,
            (m[4] * x + m[5] * y + m[6] * z + m[7]) / w,
            (m[8] * x + m[9] * y + m[10] * z + m[11]) / w];
  }

  function mulV4(m, v) {            // row-major @ vec4
    const x = v[0], y = v[1], z = v[2], w = v[3];
    return [m[0] * x + m[1] * y + m[2] * z + m[3] * w,
            m[4] * x + m[5] * y + m[6] * z + m[7] * w,
            m[8] * x + m[9] * y + m[10] * z + m[11] * w,
            m[12] * x + m[13] * y + m[14] * z + m[15] * w];
  }

  MM.math = {
    m4, mul, perspective, lookAt, trs, invert, transformPoint, mulV4,
    clamp: (v, a, b) => Math.max(a, Math.min(b, v)),
  };
})();

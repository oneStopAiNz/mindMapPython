/* MindMap viewer — GLSL ES 3.00 ports of app/shaders.py + render/sao.py.
 * Every lighting/fog expression is copied token-for-token; the values the
 * Python sources baked via f-strings (fog, light distance, SAO params) are
 * uniforms fed from the export's style dict instead. */
(function () {
  'use strict';
  const MM = (window.MM = window.MM || {});

  const HEAD = '#version 300 es\nprecision highp float;\n';
  const FOG = 'uniform vec3 uFogColor; uniform float uFogDensity;\n';
  const FOGCALC =
    'float depth = length(v_world - u_camera_pos);\n' +
    'float fog = 1.0 - exp(-uFogDensity * uFogDensity * depth * depth);\n';

  // ------------------------------------------------------------- lambert
  MM.SH = MM.SH || {};
  MM.SH.VERT_LAMBERT = HEAD +
    'in vec3 in_position; in vec3 in_normal;\n' +
    'uniform mat4 u_mvp; uniform mat4 u_model;\n' +
    'out vec3 v_world; out vec3 v_normal;\n' +
    'void main() {\n' +
    '  vec4 wp = u_model * vec4(in_position, 1.0);\n' +
    '  v_world = wp.xyz;\n' +
    '  v_normal = normalize(mat3(u_model) * in_normal);\n' +
    '  gl_Position = u_mvp * wp;\n}\n';

  MM.SH.FRAG_LAMBERT = HEAD +
    'in vec3 v_world; in vec3 v_normal;\n' +
    'uniform vec3 u_color; uniform vec3 u_camera_pos; uniform float uEm;\n' +
    'uniform int uPlCount; uniform vec3 uPlPos[24]; uniform vec3 uPlCol[24];\n' +
    'uniform float uLightDist;\n' + FOG + 'out vec4 frag;\n' +
    'void main() {\n' +
    '  vec3 N = normalize(v_normal);\n' +
    '  vec3 amb = vec3(0.3333, 0.3333, 0.3333);\n' +
    '  vec3 L1 = normalize(vec3(0.0, 1500.0, 1000.0));\n' +
    '  vec3 L2 = normalize(vec3(-1.0, -1.0, -1.0));\n' +
    '  vec3 c1 = vec3(0.0, 0.0, 1.0) * 0.9 * max(dot(N, -L1), 0.0);\n' +
    '  vec3 c2 = vec3(0.0, 0.133, 0.533) * 0.9 * max(dot(N, -L2), 0.0);\n' +
    '  vec3 toPoint = vec3(0.0, 200.0, 200.0) - v_world;\n' +
    '  float pd = length(toPoint);\n' +
    '  vec3 cp = vec3(0.5) * 2.2 * max(dot(N, toPoint / pd), 0.0) / (1.0 + 0.004 * pd);\n' +
    '  vec3 col = (amb + c1 + c2 + cp) * 0.35;\n' +
    '  for (int i = 0; i < 24; i++) {\n' +
    '    if (i >= uPlCount) break;\n' +
    '    vec3 Lv = uPlPos[i] - v_world;\n' +
    '    float dl = length(Lv);\n' +
    '    float att = clamp((uLightDist - dl) / 20.0, 0.0, 1.0);\n' +
    '    col += uPlCol[i] * att * max(dot(N, Lv / max(dl, 1e-5)), 0.0) * 0.08;\n' +
    '  }\n' +
    '  vec3 base = u_color * (0.55 + 0.45 * max(dot(N, vec3(0.2, 1.0, 0.4)), 0.0));\n' +
    '  vec3 outc = base * col + u_color * uEm;\n' + FOGCALC +
    '  frag = vec4(mix(outc, uFogColor, fog), 1.0);\n}\n';

  // ------------------------------------------------------------- text
  MM.SH.FRAG_TEXT = HEAD +
    'in vec3 v_world; in vec3 v_normal;\n' +
    'uniform vec3 u_color; uniform vec3 u_camera_pos; uniform float uEm;\n' +
    'uniform float uSpec; uniform float uShin;\n' +
    'uniform int uPlCount; uniform vec3 uPlPos[24]; uniform vec3 uPlCol[24];\n' +
    'uniform float uLightDist;\n' + FOG + 'out vec4 frag;\n' +
    'vec3 glint(vec3 N, vec3 L, vec3 V, vec3 lightCol, float k) {\n' +
    '  vec3 H = normalize(L + V);\n' +
    '  return lightCol * k * max(dot(N, L), 0.0) * pow(max(dot(N, H), 0.0), uShin);\n' +
    '}\n' +
    'void main() {\n' +
    '  vec3 N = normalize(v_normal);\n' +
    '  vec3 V = normalize(u_camera_pos - v_world);\n' +
    '  vec3 amb = vec3(0.3333, 0.3333, 0.3333);\n' +
    '  vec3 L1 = normalize(vec3(0.0, 1500.0, 1000.0));\n' +
    '  vec3 L2 = normalize(vec3(-1.0, -1.0, -1.0));\n' +
    '  vec3 c1 = vec3(0.0, 0.0, 1.0) * 0.9 * max(dot(N, -L1), 0.0);\n' +
    '  vec3 c2 = vec3(0.0, 0.133, 0.533) * 0.9 * max(dot(N, -L2), 0.0);\n' +
    '  vec3 toPoint = vec3(0.0, 200.0, 200.0) - v_world;\n' +
    '  float pd = length(toPoint);\n' +
    '  vec3 cp = vec3(0.5) * 2.2 * max(dot(N, toPoint / pd), 0.0) / (1.0 + 0.004 * pd);\n' +
    '  vec3 col = (amb + c1 + c2 + cp) * 0.35;\n' +
    '  for (int i = 0; i < 24; i++) {\n' +
    '    if (i >= uPlCount) break;\n' +
    '    vec3 Lv = uPlPos[i] - v_world;\n' +
    '    float dl = length(Lv);\n' +
    '    float att = clamp((uLightDist - dl) / 20.0, 0.0, 1.0);\n' +
    '    col += uPlCol[i] * att * max(dot(N, Lv / max(dl, 1e-5)), 0.0) * 0.08;\n' +
    '  }\n' +
    '  vec3 base = u_color * (0.55 + 0.45 * max(dot(N, vec3(0.2, 1.0, 0.4)), 0.0));\n' +
    '  vec3 outc = base * col + u_color * uEm;\n' +
    '  float fres = 0.25 + 0.75 * pow(1.0 - max(dot(N, V), 0.0), 3.0);\n' +
    '  vec3 spec = vec3(0.0);\n' +
    '  spec += glint(N, -L1, V, vec3(0.55, 0.70, 1.0), 0.8);\n' +
    '  spec += glint(N, -L2, V, vec3(0.20, 0.45, 0.95), 0.4);\n' +
    '  spec += glint(N, toPoint / pd, V, vec3(1.0, 0.95, 0.85), 1.6 / (1.0 + 0.004 * pd));\n' +
    '  for (int i = 0; i < 24; i++) {\n' +
    '    if (i >= uPlCount) break;\n' +
    '    vec3 Lv = uPlPos[i] - v_world;\n' +
    '    float dl = length(Lv);\n' +
    '    float att = clamp((uLightDist - dl) / 20.0, 0.0, 1.0);\n' +
    '    spec += glint(N, Lv / max(dl, 1e-5), V, uPlCol[i], att * 2.6);\n' +
    '  }\n' +
    '  outc += spec * fres * uSpec;\n' + FOGCALC +
    '  frag = vec4(mix(outc, uFogColor, fog), 1.0);\n}\n';

  // ------------------------------------------------------------- basic
  MM.SH.VERT_BASIC = HEAD +
    'in vec3 in_position;\nuniform mat4 u_mvp;\nout vec3 v_world;\n' +
    'void main() { v_world = in_position; gl_Position = u_mvp * vec4(in_position, 1.0); }\n';

  MM.SH.FRAG_BASIC = HEAD +
    'in vec3 v_world;\nuniform vec3 u_color; uniform vec3 u_camera_pos;\n' +
    'uniform float uFogDensity;\nout vec4 frag;\n' +
    'void main() {\n' +
    '  float depth = length(v_world - u_camera_pos);\n' +
    '  float fog = 1.0 - exp(-uFogDensity * uFogDensity * depth * depth);\n' +
    '  frag = vec4(mix(u_color, vec3(0.0), fog), 1.0);\n}\n';

  // ------------------------------------------------------------- ground
  MM.SH.FRAG_GROUND = HEAD +
    'in vec3 v_world;\nuniform vec3 u_camera_pos;\n' +
    'uniform float uFogDensity; uniform float uCell;\nout vec4 frag;\n' +
    'void main() {\n' +
    '  vec2 g = abs(fract(v_world.xz / uCell + 0.5) - 0.5) / max(fwidth(v_world.xz / uCell), 1e-5);\n' +
    '  float line = 1.0 - min(min(g.x, g.y) / 1.2, 1.0);\n' +
    '  vec3 base = vec3(0.012, 0.010, 0.13);\n' +
    '  vec3 col = mix(base, vec3(0.08, 0.55, 0.95), line * 0.85);\n' +
    '  float depth = length(v_world - u_camera_pos);\n' +
    '  float fog = 1.0 - exp(-uFogDensity * uFogDensity * depth * depth);\n' +
    '  frag = vec4(mix(col, vec3(0.0), fog), 1.0);\n}\n';

  // ------------------------------------------------------------- glitch
  MM.SH.VERT_GLITCH = HEAD +
    'in vec3 in_position;\nuniform mat4 u_mvp; uniform mat4 u_model;\nout vec3 v_position;\n' +
    'void main() { v_position = in_position; gl_Position = u_mvp * u_model * vec4(in_position, 1.0); }\n';

  MM.SH.FRAG_GLITCH = HEAD +
    'in vec3 v_position;\nuniform float u_time;\nout vec4 frag;\n' +
    'float rect(vec2 pt, vec2 size, vec2 center) {\n' +
    '  vec2 halfsize = size * 0.5;\n  vec2 p = pt - center;\n' +
    '  float horz = step(-halfsize.x, p.x) - step(halfsize.x, p.x);\n' +
    '  float vert = step(-halfsize.y, p.y) - step(halfsize.y, p.y);\n' +
    '  return horz * vert;\n}\n' +
    'void main() {\n' +
    '  vec2 center = vec2(cos(u_time) * 0.5, sin(u_time) * 0.5);\n' +
    '  vec3 color = vec3(1.0, 0.0, 0.0) * rect(v_position.xy, vec2(0.5), center);\n' +
    '  vec3 color2 = vec3(0.0, 1.0, 0.0) * rect(v_position.xy, vec2(0.1), center * 0.5);\n' +
    '  frag = vec4(color + color2, 1.0);\n}\n';

  // ------------------------------------------------------------- tex (GLB)
  MM.SH.VERT_TEX = HEAD +
    'in vec3 in_position; in vec3 in_normal; in vec2 in_uv;\n' +
    'uniform mat4 u_mvp; uniform mat4 u_model;\n' +
    'out vec3 v_world; out vec3 v_normal; out vec2 v_uv;\n' +
    'void main() {\n' +
    '  vec4 wp = u_model * vec4(in_position, 1.0);\n' +
    '  v_world = wp.xyz;\n' +
    '  v_normal = normalize(mat3(u_model) * in_normal);\n' +
    '  v_uv = in_uv;\n' +
    '  gl_Position = u_mvp * wp;\n}\n';

  MM.SH.FRAG_TEX = HEAD +
    'in vec3 v_world; in vec3 v_normal; in vec2 v_uv;\n' +
    'uniform vec3 u_color; uniform vec3 u_camera_pos;\n' +
    'uniform sampler2D uTex; uniform int uUseTex;\n' +
    'uniform vec4 u_tone;   // tone popup: y=gamma z=contrast w=sat (x rides u_color)\n' +
    'uniform int uPlCount; uniform vec3 uPlPos[24]; uniform vec3 uPlCol[24];\n' +
    'uniform float uLightDist; uniform float uFogDensity;\nout vec4 frag;\n' +
    'void main() {\n' +
    '  vec3 N = normalize(v_normal);\n' +
    '  vec3 albedo = u_color;\n  float alpha = 1.0;\n' +
    '  if (uUseTex == 1) {\n' +
    '    vec4 t = texture(uTex, v_uv);\n' +
    '    albedo *= t.rgb; alpha = t.a;\n' +
    '  }\n' +
    '  vec3 amb = vec3(0.3333);\n' +
    '  vec3 L1 = normalize(vec3(0.0, 1500.0, 1000.0));\n' +
    '  vec3 L2 = normalize(vec3(-1.0, -1.0, -1.0));\n' +
    '  vec3 c1 = vec3(0.0, 0.0, 1.0) * 0.9 * max(dot(N, -L1), 0.0);\n' +
    '  vec3 c2 = vec3(0.0, 0.133, 0.533) * 0.9 * max(dot(N, -L2), 0.0);\n' +
    '  vec3 col = (amb + c1 + c2) * 0.8;\n' +
    '  for (int i = 0; i < 24; i++) {\n' +
    '    if (i >= uPlCount) break;\n' +
    '    vec3 Lv = uPlPos[i] - v_world;\n' +
    '    float dl = length(Lv);\n' +
    '    float att = clamp((uLightDist - dl) / 20.0, 0.0, 1.0);\n' +
    '    col += uPlCol[i] * att * max(dot(N, Lv / max(dl, 1e-5)), 0.0) * 0.08;\n' +
    '  }\n' +
    '  vec3 outc = albedo * (col * 0.7 + 0.18);\n' +
    '  outc = (outc - 0.5) * u_tone.z + 0.5;\n' +
    '  outc = pow(max(outc, vec3(0.0)), vec3(1.0 / max(u_tone.y, 0.01)));\n' +
    '  outc = mix(vec3(dot(outc, vec3(0.2126, 0.7152, 0.0722))), outc, u_tone.w);\n' +
    '  float depth = length(v_world - u_camera_pos);\n' +
    '  float fog = 1.0 - exp(-uFogDensity * uFogDensity * depth * depth);\n' +
    '  frag = vec4(mix(outc, vec3(0.0), fog), alpha);\n}\n';

  // ------------------------------------------------------------- mask
  MM.SH.VERT_MASK = HEAD +
    'in vec3 in_position;\nuniform mat4 u_mvp; uniform mat4 u_model;\n' +
    'void main() { gl_Position = u_mvp * u_model * vec4(in_position, 1.0); }\n';
  MM.SH.FRAG_MASK = HEAD +
    'uniform vec2 u_slot;\nout vec4 frag;\n' +
    'void main() { frag = vec4(u_slot, 0.0, 1.0); }\n';

  MM.SH.FRAG_SEL_OUTLINE = HEAD +
    'uniform sampler2D uScene; uniform sampler2D uSel;\n' +
    'uniform vec2 uTexel; uniform float uThick;\n' +
    'uniform vec3 uActive; uniform vec3 uExtra;\n' +
    'in vec2 vUv; out vec4 frag;\n' +
    'void main() {\n' +
    '  vec4 sc = texture(uScene, vUv);\n' +
    '  vec2 sel = texture(uSel, vUv).rg;\n' +
    '  float dilA = 0.0, dilE = 0.0;\n' +
    '  for (int i = 0; i < 16; i++) {\n' +
    '    float a = float(i) * 0.3926940;\n' +
    '    vec2 off = vec2(cos(a), sin(a)) * uTexel * uThick;\n' +
    '    vec2 s = texture(uSel, vUv + off).rg;\n' +
    '    dilA = max(dilA, s.r); dilE = max(dilE, s.g);\n' +
    '  }\n' +
    '  float ringA = clamp(dilA - clamp(sel.r, 0.0, 1.0), 0.0, 1.0);\n' +
    '  float ringE = clamp(dilE - clamp(sel.g, 0.0, 1.0), 0.0, 1.0);\n' +
    '  float strokeA = clamp(ringA * 1.6, 0.0, 1.0);\n' +
    '  float strokeE = clamp(ringE * 1.6, 0.0, 1.0);\n' +
    '  frag = vec4(sc.rgb + uActive * strokeA + uExtra * strokeE, 1.0);\n}\n';

  // ------------------------------------------------------------- splats
  /* app/shaders.py VERT_SPLAT port, token-for-token. ES 3.00 has texelFetch
     and matrix inverse, so the reference CUDA math (cov3D -> Jacobian cov2D
     -> eigen quad -> SH bands 0-3) transfers unchanged. highp samplers: the
     core texture holds world-scale f32 centers; lowp default sampler precision
     would clamp them. */
  const SHEAD = HEAD + 'precision highp sampler2D;\n';
  MM.SH.VERT_SPLAT = SHEAD +
    'in vec2 in_corner; in int in_ord;\n' +
    'uniform mat4 u_model; uniform mat4 u_view; uniform mat4 u_viewproj;\n' +
    'uniform vec2 u_viewport; uniform vec2 u_focal;\n' +
    'uniform vec3 u_cam_pos;\n' +
    'uniform sampler2D u_tex_core; uniform sampler2D u_tex_shape;\n' +
    'uniform sampler2D u_tex_sh;\n' +
    'uniform int u_w_core; uniform int u_w_shape; uniform int u_w_sh;\n' +
    'uniform int u_has_sh;\n' +
    'uniform float u_alpha_cut; uniform float u_max_radius;\n' +
    'out vec2 v_xy; out vec3 v_conic; out vec3 v_col;\n' +
    'out float v_alpha; out float v_fogd;\n' +
    'vec4 fetch1(sampler2D t, int lin, int w) {\n' +
    '  return texelFetch(t, ivec2(lin % w, lin / w), 0);\n}\n' +
    'vec3 sh_at(int si, int j) {\n' +
    '  return fetch1(u_tex_sh, si * 16 + j, u_w_sh).rgb;\n}\n' +
    'void main() {\n' +
    '  int si = in_ord;\n' +
    '  vec4 core = fetch1(u_tex_core, si, u_w_core);\n' +
    '  vec4 qq = fetch1(u_tex_shape, si * 3, u_w_shape);\n' +
    '  vec4 sd = fetch1(u_tex_shape, si * 3 + 1, u_w_shape);\n' +
    '  vec4 cd = fetch1(u_tex_shape, si * 3 + 2, u_w_shape);\n' +
    '  if (core.w < u_alpha_cut) { gl_Position = vec4(2.0); return; }\n' +
    '  vec4 wp = u_model * vec4(core.xyz, 1.0);\n' +
    '  vec4 cv = u_view * wp;\n' +
    '  float d = -cv.z;\n' +
    '  if (d < 0.05) { gl_Position = vec4(2.0); return; }\n' +
    '  vec4 cp = u_viewproj * wp;\n' +
    '  if (cp.w <= 0.0) { gl_Position = vec4(2.0); return; }\n' +
    '  float r = qq.x, x = qq.y, y = qq.z, z = qq.w;\n' +
    '  mat3 R = mat3(vec3(1.0 - 2.0 * (y * y + z * z), 2.0 * (x * y - r * z),\n' +
    '                     2.0 * (x * z + r * y)),\n' +
    '                 vec3(2.0 * (x * y + r * z), 1.0 - 2.0 * (x * x + z * z),\n' +
    '                      2.0 * (y * z - r * x)),\n' +
    '                 vec3(2.0 * (x * z - r * y), 2.0 * (y * z + r * x),\n' +
    '                      1.0 - 2.0 * (x * x + y * y)));\n' +
    '  mat3 DS = mat3(vec3(sd.x, 0.0, 0.0), vec3(0.0, sd.y, 0.0),\n' +
    '                 vec3(0.0, 0.0, sd.z));\n' +
    '  mat3 MS = DS * R;\n' +
    '  mat3 S3 = transpose(MS) * MS;\n' +
    '  mat4 VM = u_view * u_model;\n' +
    '  vec3 w0 = vec3(VM[0][0], VM[1][0], VM[2][0]);\n' +
    '  vec3 w1 = vec3(VM[0][1], VM[1][1], VM[2][1]);\n' +
    '  vec3 w2 = vec3(VM[0][2], VM[1][2], VM[2][2]);\n' +
    '  vec3 T0 = u_focal.x * (w0 + cv.x * w2 / d) / d;\n' +
    '  vec3 T1 = u_focal.y * (w1 + cv.y * w2 / d) / d;\n' +
    '  float a = dot(T0, S3 * T0) + 0.3;\n' +
    '  float b = dot(T0, S3 * T1);\n' +
    '  float c = dot(T1, S3 * T1) + 0.3;\n' +
    '  float det = a * c - b * b;\n' +
    '  if (det <= 1e-9) { gl_Position = vec4(2.0); return; }\n' +
    '  v_conic = vec3(c, -b, a) / det;\n' +
    '  float mid = 0.5 * (a + c);\n' +
    '  float disc = sqrt(max(mid * mid - det, 0.0));\n' +
    '  float l1 = mid + disc, l2 = mid - disc;\n' +
    '  vec2 u1 = abs(b) > 1e-6 ? normalize(vec2(b, l1 - a))\n' +
    '                          : (a >= c ? vec2(1.0, 0.0) : vec2(0.0, 1.0));\n' +
    '  vec2 u2 = vec2(-u1.y, u1.x);\n' +
    '  float e1 = min(2.6 * sqrt(max(l1, 0.0)), u_max_radius);\n' +
    '  float e2 = min(2.6 * sqrt(max(l2, 0.0)), u_max_radius);\n' +
    '  vec2 off = in_corner.x * e1 * u1 + in_corner.y * e2 * u2;\n' +
    '  vec3 col = cd.rgb;\n' +
    '  if (u_has_sh == 1) {\n' +
    '    vec3 daw = normalize(wp.xyz - u_cam_pos);\n' +
    '    vec3 dai = transpose(inverse(mat3(u_model))) * daw;\n' +
    '    vec3 dir = normalize(vec3(dai.x, -dai.z, dai.y));\n' +
    '    float X = dir.x, Y = dir.y, Z = dir.z;\n' +
    '    float xx = X * X, yy = Y * Y, zz = Z * Z;\n' +
    '    float xy = X * Y, yz = Y * Z, xz = X * Z;\n' +
    '    const float C1 = 0.4886025111690151;\n' +
    '    col += vec3(-C1 * Y * sh_at(si, 1).r + C1 * Z * sh_at(si, 2).r\n' +
    '                - C1 * X * sh_at(si, 3).r,\n' +
    '                -C1 * Y * sh_at(si, 1).g + C1 * Z * sh_at(si, 2).g\n' +
    '                - C1 * X * sh_at(si, 3).g,\n' +
    '                -C1 * Y * sh_at(si, 1).b + C1 * Z * sh_at(si, 2).b\n' +
    '                - C1 * X * sh_at(si, 3).b);\n' +
    '    const float D0 = 1.0925484305920792, D1 = -1.0925484305920792;\n' +
    '    const float D2 = 0.31539156525252005, D4 = 0.5462742152960396;\n' +
    '    vec3 b2 = D0 * xy * sh_at(si, 4) + D1 * yz * sh_at(si, 5)\n' +
    '            + D2 * (2.0 * zz - xx - yy) * sh_at(si, 6)\n' +
    '            + D1 * xz * sh_at(si, 7) + D4 * (xx - yy) * sh_at(si, 8);\n' +
    '    col += b2;\n' +
    '    const float E0 = -0.5900435899266435, E1 = 2.890611442640579;\n' +
    '    const float E2 = -0.4570457994644658, E3 = 0.3731763325901154;\n' +
    '    const float E5 = 1.4453057213202894;\n' +
    '    vec3 b3 = E0 * Y * (3.0 * xx - yy) * sh_at(si, 9)\n' +
    '            + E1 * xy * Z * sh_at(si, 10)\n' +
    '            + E2 * Y * (4.0 * zz - xx - yy) * sh_at(si, 11)\n' +
    '            + E3 * Z * (2.0 * zz - 3.0 * xx - 3.0 * yy) * sh_at(si, 12)\n' +
    '            + E2 * X * (4.0 * zz - xx - yy) * sh_at(si, 13)\n' +
    '            + E5 * Z * (xx - yy) * sh_at(si, 14)\n' +
    '            + E0 * X * (xx - 3.0 * yy) * sh_at(si, 15);\n' +
    '    col += b3;\n' +
    '  }\n' +
    '  v_col = col;\n' +
    '  v_xy = off;\n' +
    '  v_alpha = core.w;\n' +
    '  v_fogd = length(wp.xyz - u_cam_pos);\n' +
    '  vec2 ndc = cp.xy / cp.w + off * 2.0 / u_viewport;\n' +
    '  gl_Position = vec4(ndc, cp.z / cp.w, 1.0);\n}\n';

  /* app/shaders.py FRAG_SPLAT. The f-string constants become style-dict
     uniforms (viewer convention, see style.py); the second output feeds the
     RT's splat-coverage attachment, read by FRAG_COMPOSITE. */
  MM.SH.FRAG_SPLAT = SHEAD +
    'in vec2 v_xy; in vec3 v_conic; in vec3 v_col;\nin float v_alpha; in float v_fogd;\n' +
    'layout(location = 0) out vec4 frag;\n' +
    'layout(location = 1) out vec4 fragCov;\n' +
    'uniform vec3 uFogColor; uniform float uFogDensity; uniform float u_fog_off;\n' +
    'uniform vec4 u_tone;             // tone popup: x=br y=gamma z=contrast w=sat\n' +
    'void main() {\n' +
    '  float dx = v_xy.x, dy = v_xy.y;\n' +
    '  float power = -0.5 * (v_conic.x * dx * dx + v_conic.z * dy * dy)\n' +
    '                - v_conic.y * dx * dy;\n' +
    '  if (power > 0.0) discard;\n' +
    '  float al = min(0.99, v_alpha * exp(max(power, -12.0)));\n' +
    '  if (al < 0.004) discard;\n' +
    '  vec3 outc = v_col * u_tone.x;\n' +
    '  outc = (outc - 0.5) * u_tone.z + 0.5;\n' +
    '  outc = pow(max(outc, vec3(0.0)), vec3(1.0 / max(u_tone.y, 0.01)));\n' +
    '  outc = mix(vec3(dot(outc, vec3(0.2126, 0.7152, 0.0722))), outc, u_tone.w);\n' +
    '  outc = max(outc, 0.0);\n' +
    '  float fog = (1.0 - exp(-uFogDensity * uFogDensity * v_fogd * v_fogd))\n' +
    '              * (1.0 - u_fog_off);\n' +
    '  outc = mix(outc, uFogColor, fog);\n' +
    '  frag = vec4(outc, al);\n' +
    '  fragCov = vec4(1.0, 0.0, 0.0, 1.0);\n}\n';

  // ------------------------------------------------------------- quad
  MM.SH.VERT_QUAD = HEAD +
    'in vec2 in_xy;\nout vec2 vUv;\n' +
    'void main() { vUv = in_xy * 0.5 + 0.5; gl_Position = vec4(in_xy, 0.0, 1.0); }\n';

  MM.SH.FRAG_SAO = HEAD +
    'in vec2 vUv;\nuniform sampler2D uDepth;\n' +
    'uniform mat4 uProj; uniform mat4 uInvProj;\n' +
    'uniform float uNear; uniform float uFar; uniform vec2 uSize;\n' +
    'uniform float uScale; uniform float uIntensity; uniform float uBias;\n' +
    'uniform float uKernelRadius;\nout vec4 frag;\n' +
    'const float EPS = 1e-6;\nconst float PI2 = 6.283185307179586;\n' +
    'const int NUM_SAMPLES = 7;\nconst int NUM_RINGS = 4;\n' +
    'const float ANGLE_STEP = PI2 * float(NUM_RINGS) / float(NUM_SAMPLES);\n' +
    'const float INV_NUM_SAMPLES = 1.0 / float(NUM_SAMPLES);\n' +
    'float rnd(vec2 co) { return fract(sin(dot(co, vec2(12.9898, 78.233))) * 43758.5453); }\n' +
    'float getDepth(vec2 uv) { return texture(uDepth, uv).x; }\n' +
    'float getViewZ(float depth) { return (uNear * uFar) / ((uFar - uNear) * depth - uFar); }\n' +
    'vec3 getViewPosition(vec2 uv, float depth, float viewZ) {\n' +
    '  float clipW = uProj[2][3] * viewZ + uProj[3][3];\n' +
    '  vec4 clip = vec4((vec3(uv, depth) - 0.5) * 2.0, 1.0);\n' +
    '  clip *= clipW;\n' +
    '  return (uInvProj * clip).xyz;\n}\n' +
    'float getOcclusion(vec3 cpos, vec3 cnorm, vec3 spos) {\n' +
    '  vec3 d = spos - cpos;\n  float vd = length(d);\n' +
    '  float ssd = (uScale / uFar) * vd;\n' +
    '  return max(0.0, (dot(cnorm, d) / ssd) - uBias) / (1.0 + ssd * ssd);\n}\n' +
    'void main() {\n' +
    '  float depth = getDepth(vUv);\n' +
    '  if (depth >= (1.0 - EPS)) discard;\n' +
    '  float viewZ = getViewZ(depth);\n' +
    '  vec3 viewPos = getViewPosition(vUv, depth, viewZ);\n' +
    '  vec3 N = normalize(cross(dFdx(viewPos), dFdy(viewPos)));\n' +
    '  float angle = rnd(vUv) * PI2;\n' +
    '  vec2 radius = vec2(uKernelRadius * INV_NUM_SAMPLES) / uSize;\n' +
    '  vec2 radiusStep = radius;\n' +
    '  float occSum = 0.0, wSum = 0.0;\n' +
    '  for (int i = 0; i < NUM_SAMPLES; i++) {\n' +
    '    vec2 sampleUv = vUv + vec2(cos(angle), sin(angle)) * radius;\n' +
    '    radius += radiusStep; angle += ANGLE_STEP;\n' +
    '    float sd = getDepth(sampleUv);\n' +
    '    if (sd >= (1.0 - EPS)) continue;\n' +
    '    float svz = getViewZ(sd);\n' +
    '    vec3 spos = getViewPosition(sampleUv, sd, svz);\n' +
    '    occSum += getOcclusion(viewPos, N, spos); wSum += 1.0;\n' +
    '  }\n' +
    '  if (wSum == 0.0) discard;\n' +
    '  float ao = occSum * (uIntensity / wSum);\n' +
    '  frag = vec4(vec3(1.0 - ao), 1.0);\n}\n';

  // (uProj/uInvProj are uploaded with transpose:true from row-major data, so
  // GLSL sees the identical mathematical matrices the app feeds moderngl.)

  MM.SH.FRAG_BLUR = HEAD +
    'in vec2 vUv;\nuniform sampler2D uDiffuse; uniform sampler2D uDepth;\n' +
    'uniform vec2 uSize; uniform float uNear; uniform float uFar;\n' +
    'uniform float uDepthCutoff; uniform vec2 uOffsets[9]; uniform float uWeights[9];\n' +
    'out vec4 frag;\n' +
    'const float EPS = 1e-6;\n' +
    'float getDepth(vec2 uv) { return texture(uDepth, uv).x; }\n' +
    'float getViewZ(float depth) { return (uNear * uFar) / ((uFar - uNear) * depth - uFar); }\n' +
    'void main() {\n' +
    '  float depth = getDepth(vUv);\n' +
    '  if (depth >= (1.0 - EPS)) discard;\n' +
    '  float centerViewZ = -getViewZ(depth);\n' +
    '  bool rBreak = false, lBreak = false;\n' +
    '  float weightSum = uWeights[0];\n' +
    '  vec4 sum = texture(uDiffuse, vUv) * weightSum;\n' +
    '  for (int i = 1; i <= 8; i++) {\n' +
    '    float w = uWeights[i];\n' +
    '    vec2 off = uOffsets[i] / uSize;\n' +
    '    vec2 suv = vUv + off;\n' +
    '    float vz = -getViewZ(getDepth(suv));\n' +
    '    if (abs(vz - centerViewZ) > uDepthCutoff) rBreak = true;\n' +
    '    if (!rBreak) { sum += texture(uDiffuse, suv) * w; weightSum += w; }\n' +
    '    suv = vUv - off;\n' +
    '    vz = -getViewZ(getDepth(suv));\n' +
    '    if (abs(vz - centerViewZ) > uDepthCutoff) lBreak = true;\n' +
    '    if (!lBreak) { sum += texture(uDiffuse, suv) * w; weightSum += w; }\n' +
    '  }\n' +
    '  frag = sum / weightSum;\n}\n';

  MM.SH.FRAG_COMPOSITE = HEAD +
    'in vec2 vUv;\nuniform sampler2D uColor; uniform sampler2D uMask;\n' +
    'uniform sampler2D uCov;\n' +
    'uniform float uUseMask;\nout vec4 frag;\n' +
    'void main() {\n' +
    '  vec3 c = texture(uColor, vUv).rgb;\n' +
    '  if (uUseMask > 0.5) {\n' +
    /* render/sao.py twin: the AO depth buffer only knows the opaque scene, so
       fade the mask out wherever splats are the visible surface. Coverage is
       all-zero (cleared each frame) without splats -> byte-identical output. */
    '    float cov = clamp(texture(uCov, vUv).r, 0.0, 1.0);\n' +
    '    c *= mix(texture(uMask, vUv).rgb, vec3(1.0), cov);\n' +
    '  }\n' +
    '  frag = vec4(c, 1.0);\n}\n';

  MM.SH.FRAG_PRESENT = HEAD +
    'in vec2 vUv;\nuniform sampler2D uTex;\nout vec4 frag;\n' +
    'void main() { frag = vec4(texture(uTex, vUv).rgb, 1.0); }\n';
})();

/* MindMap viewer — per-scene GPU models + the paint passes.
 * Mirrors app/viewport_paint.py draw order and uniforms:
 *   ground -> fillers -> assets -> topics -> links/axis/wire -> text -> splats
 * plus the OutlineMixin selection-mask pass (viewport_outline.py). */
(function () {
  'use strict';
  const MM = (window.MM = window.MM || {});
  const M = MM.math;

  /* render/procedural.cube_geometry — unit cube, flat normals, 36 verts */
  function unitCube() {
    const faces = [
      [[0, 0, 1], [[1, -1, 1], [1, 1, 1], [-1, 1, 1], [1, -1, 1], [-1, 1, 1], [-1, -1, 1]]],
      [[0, 0, -1], [[-1, -1, -1], [1, 1, -1], [1, -1, -1], [-1, -1, -1], [-1, 1, -1], [1, 1, -1]]],
      [[0, 1, 0], [[-1, 1, 1], [1, 1, 1], [1, 1, -1], [-1, 1, 1], [1, 1, -1], [-1, 1, -1]]],
      [[0, -1, 0], [[-1, -1, -1], [1, -1, -1], [-1, -1, 1], [-1, -1, -1], [-1, -1, 1], [-1, -1, 1]]],
      [[1, 0, 0], [[1, -1, -1], [1, 1, -1], [1, 1, 1], [1, -1, -1], [1, 1, 1], [1, -1, 1]]],
      [[-1, 0, 0], [[-1, -1, 1], [-1, 1, -1], [-1, 1, 1], [-1, -1, 1], [-1, -1, -1], [-1, 1, -1]]],
    ];
    const v = [], n = [];
    for (const [nn, tris] of faces) {
      for (const vtx of tris) {
        v.push(vtx[0] * 0.5, vtx[1] * 0.5, vtx[2] * 0.5);
        n.push(nn[0], nn[1], nn[2]);
      }
    }
    return { pos: new Float32Array(v), nor: new Float32Array(n) };
  }
  const CUBE = unitCube();

  /* viewport_paint._filler_bake — CPU-transform one cluster to world soup */
  function bakeCluster(cubes) {
    const outV = new Float32Array(cubes.length * 108);
    const outN = new Float32Array(cubes.length * 108);
    for (let j = 0; j < cubes.length; j++) {
      const q = cubes[j];
      const m = M.trs([q[0], q[1], q[2]], [q[3], q[4], q[5]], [q[6], q[7], q[8]]);
      const base = j * 108;
      for (let k = 0; k < 36; k++) {
        const x = CUBE.pos[k * 3], y = CUBE.pos[k * 3 + 1], z = CUBE.pos[k * 3 + 2];
        outV[base + k * 3] = m[0] * x + m[1] * y + m[2] * z + m[3];
        outV[base + k * 3 + 1] = m[4] * x + m[5] * y + m[6] * z + m[7];
        outV[base + k * 3 + 2] = m[8] * x + m[9] * y + m[10] * z + m[11];
        const nx = CUBE.nor[k * 3], ny = CUBE.nor[k * 3 + 1], nz = CUBE.nor[k * 3 + 2];
        outN[base + k * 3] = m[0] * nx + m[1] * ny + m[2] * nz;
        outN[base + k * 3 + 1] = m[4] * nx + m[5] * ny + m[6] * nz;
        outN[base + k * 3 + 2] = m[8] * nx + m[9] * ny + m[10] * nz;
      }
    }
    return { pos: outV, nor: outN };
  }

  /* one baked GLB payload (deduped by sha — like the app's payload cache) */
  class PayloadGL {
    constructor(app, sha) {
      const gl = app.gl, bin = app.bin;
      this.gl = gl;
      this.parts = [];
      for (const part of app.meta.payloads[sha].parts) {
        const pos = gl.buffer(bin.floats(part.pos));
        const nor = gl.buffer(bin.floats(part.nor));
        const uv = gl.buffer(bin.floats(part.uv));
        const ib = gl.buffer(bin.indices(part.idx), gl.gl.ELEMENT_ARRAY_BUFFER);
        const vao = gl.vao(app.progs.tex, {
          in_position: [pos, 3], in_normal: [nor, 3], in_uv: [uv, 2],
        }, ib);
        // mask VAO MUST bind the index buffer too: positions alone are a
        // vertex table — un-indexed draws are garbage (same trap the app's
        // viewport_outline.py documents), and a VAO with no element buffer
        // makes drawElements a silent INVALID_OPERATION (no asset outline).
        const maskVao = gl.vao(app.progs.mask, { in_position: [pos, 3] }, ib);
        this.parts.push({ vao, maskVao, count: part.idx.n / 4,
                          color: part.color, texRef: part.tex || null,
                          tex: null });
      }
      this.texDone = false;
    }
    async uploadTextures(app) {
      if (this.texDone) return;
      this.texDone = true;
      for (const part of this.parts) {
        if (!part.texRef) continue;
        try {
          const bmp = await MM.payload.decodeImage(app.bin.raw(part.texRef));
          part.tex = this.gl.textureFromBitmap(bmp);
          if (bmp.close) bmp.close();
        } catch (e) { /* untextured fallback — matches a failed upload */ }
      }
    }
  }

  /* ------------------------------------------------------------ scene model */
  class SceneModel {
    constructor(app, key) {
      this.app = app;
      this.key = key;
      this.data = app.meta.scenes[key];
      this.payloads = {};
      this.byUid = {};
      this.build();
    }

    build() {
      const app = this.app, gl = app.gl, bin = app.bin, d = this.data;
      const style = app.meta.style;
      const P = app.progs;

      const gx = style.world.groundHalf;
      this.groundBuf = gl.buffer(new Float32Array([
        -gx, 0, -gx, gx, 0, -gx, gx, 0, gx,
        -gx, 0, -gx, gx, 0, gx, -gx, 0, gx]));
      this.groundVao = gl.vao(P.ground, { in_position: [this.groundBuf, 3] });

      /* fillers: baked world-space soup per cluster (_rebuild_filler_gpu) */
      this.clusters = d.fillers.map((c) => {
        const b = bakeCluster(c.cubes);
        const vbo = gl.buffer(b.pos), nbo = gl.buffer(b.nor);
        return { colors: c.colors, cubes: c.cubes, count: b.pos.length / 3,
                 vao: gl.vao(P.lambert, { in_position: [vbo, 3],
                                          in_normal: [nbo, 3] }) };
      });

      this.topics = d.topics.map((t) => {
        const rec = { ...t, model: new Float32Array(t.model),
                      textModel: t.textModel ? new Float32Array(t.textModel) : null };
        if (t.uid) this.byUid['T:' + t.uid] = rec;
        return rec;
      });

      /* links (baked curves + cones + selection wire box — _rebuild_dynamic) */
      this.links = d.links.map((lk) => {
        const curve = gl.buffer(bin.floats(lk.curve));
        const cone = gl.buffer(bin.floats(lk.cone));
        const edges = gl.buffer(bin.floats(lk.edges));
        return {
          ...lk,
          curveVao: gl.vao(P.basic, { in_position: [curve, 3] }),
          curveCount: lk.curve.n / 12,
          coneVao: gl.vao(P.basic, { in_position: [cone, 3] }),
          coneCount: lk.cone.n / 12,
          edgesVao: gl.vao(P.basic, { in_position: [edges, 3] }),
        };
      });

      /* 3D assets — geometry/payload shared per sha across scenes; splat
         entries route to the texel-packed SplatPayload (mm-splat.js) */
      this.splats = [];
      this.assets = d.assets.map((a) => {
        if (!app.payloadCache[a.sha]) {
          app.payloadCache[a.sha] =
            (app.meta.payloads[a.sha] || {}).kind === 'splat'
              ? new MM.splat.SplatPayload(app, a.sha)
              : new PayloadGL(app, a.sha);
        }
        const pg = app.payloadCache[a.sha];
        const rec = { ...a, model: M.trs(a.effPos, a.rot, a.scale), pg };
        if (pg instanceof MM.splat.SplatPayload) this.splats.push(rec);
        if (a.uid) this.byUid['A:' + a.uid] = a;
        if (pg.uploadTextures) pg.uploadTextures(app);
        return rec;
      });

      /* insertion marker at its scene position (three RGB axis segments);
         marker = [x, z, y] — y defaults to the ground line for old exports */
      const [mx, mz, my = 0.5] = d.marker || [0, 0];
      const s = style.topic.markerSize;
      const seg = [];
      for (const axis of [[1, 0, 0], [0, 1, 0], [0, 0, 1]]) {
        seg.push(mx, my, mz, mx + axis[0] * s, my + axis[1] * s, mz + axis[2] * s);
      }
      this.markerBuf = gl.buffer(new Float32Array(seg));
      this.markerVao = gl.vao(P.basic, { in_position: [this.markerBuf, 3] });

      this.lights = this._lights();
    }

    _lights() {
      /* _paint_topic_lights: pad the pool to the fixed uniform-array size */
      const l = this.data.lights || [];
      const pos = [], col = [];
      for (let i = 0; i < 24; i++) {
        pos.push(i < l.length ? l[i].pos : [0, -9999, 0]);
        col.push(i < l.length ? l[i].col : [0, 0, 0]);
      }
      return { count: Math.min(l.length, 24), pos, col };
    }

    /* -------------------------------------------------------------- paint */
    drawScene(mvp, view, camPos, wpx, hpx) {
      const app = this.app, gl = app.gl, g = gl.gl, style = app.meta.style;
      const W = style.world, TP = style.topic;
      const lights = this.lights;
      const P = app.progs;

      gl.setM4(P.basic, 'u_mvp', mvp);
      gl.set3(P.basic, 'u_camera_pos', camPos);
      gl.set1f(P.basic, 'uFogDensity', W.fogDensity);

      /* -- ground (p_ground with its own vertex layout) --------------------- */
      g.depthMask(true);
      g.useProgram(P.lambert.p);
      gl.setM4(P.lambert, 'u_mvp', mvp);
      gl.set3(P.lambert, 'u_camera_pos', camPos);

      g.useProgram(P.ground.p);
      gl.setM4(P.ground, 'u_mvp', mvp);
      gl.set3(P.ground, 'u_camera_pos', camPos);
      gl.set1f(P.ground, 'uFogDensity', W.fogDensity);
      gl.set1f(P.ground, 'uCell', 48.0);
      gl.draw(this.groundVao, g.TRIANGLES, 6);

      /* -- fillers: baked soup, emissive 0.04, colours NOT clamped ---------- */
      g.useProgram(P.lambert.p);
      gl.setM4(P.lambert, 'u_model', M.trs([0, 0, 0], [0, 0, 0], [1, 1, 1]));
      gl.set1f(P.lambert, 'uEm', W.emFiller);
      this._lightsTo(P.lambert, lights);
      this._lightsTo(P.text, lights);
      this._lightsTo(P.tex, lights);
      gl.set1f(P.tex, 'uLightDist', TP.lightDistance);
      gl.set1f(P.lambert, 'uLightDist', TP.lightDistance);
      gl.set1f(P.text, 'uLightDist', TP.lightDistance);
      gl.set3(P.lambert, 'uFogColor', W.fogColor);
      gl.set1f(P.lambert, 'uFogDensity', W.fogDensity);
      gl.set3(P.text, 'uFogColor', W.fogColor);
      gl.set1f(P.text, 'uFogDensity', W.fogDensity);
      gl.set1f(P.tex, 'uFogDensity', W.fogDensity);
      gl.setM4(P.lambert, 'u_mvp', mvp);
      gl.set3(P.lambert, 'u_camera_pos', camPos);
      for (const c of this.clusters) {
        gl.set3(P.lambert, 'u_color', c.colors);
        gl.draw(c.vao, g.TRIANGLES, c.count);
      }

      /* -- GLB assets -------------------------------------------------------- */
      g.useProgram(P.tex.p);
      gl.setM4(P.tex, 'u_mvp', mvp);
      gl.set3(P.tex, 'u_camera_pos', camPos);
      g.activeTexture(g.TEXTURE0);
      for (const a of this.assets) {
        if (!a.pg.parts) continue;          // splat entries draw in the splat pass
        gl.setM4(P.tex, 'u_model', a.model);
        gl.set4(P.tex, 'u_tone', a.tone || [1, 1, 1, 1]);
        for (const part of a.pg.parts) {
          const c = part.color, t = a.tint;
          gl.set3(P.tex, 'u_color', [c[0] * t[0], c[1] * t[1], c[2] * t[2]]);
          if (part.tex) {
            gl.set1i(P.tex, 'uUseTex', 1);
            g.bindTexture(g.TEXTURE_2D, part.tex);
          } else {
            gl.set1i(P.tex, 'uUseTex', 0);
          }
          g.bindVertexArray(part.vao);
          g.drawElements(g.TRIANGLES, part.count, g.UNSIGNED_INT, 0);
          g.bindVertexArray(null);
        }
      }

      /* -- topic boxes: emissive 0.55, glitch topics on the animated shader -- */
      g.useProgram(P.lambert.p);
      gl.set1f(P.lambert, 'uEm', W.emTopic);
      g.useProgram(P.glitch.p);
      gl.setM4(P.glitch, 'u_mvp', mvp);
      gl.set1f(P.glitch, 'u_time', app.uTime);
      for (const t of this.topics) {
        if (t.glitch) {
          g.useProgram(P.glitch.p);
          gl.setM4(P.glitch, 'u_model', t.model);
          gl.draw(app.cubeOnlyVao, g.TRIANGLES, 36);
          g.useProgram(P.lambert.p);
          continue;
        }
        g.useProgram(P.lambert.p);
        gl.setM4(P.lambert, 'u_model', t.model);
        gl.set3(P.lambert, 'u_color', t.colors.box);
        gl.draw(app.cubeVao, g.TRIANGLES, 36);
      }

      /* -- link overlay: curves + cones + marker + selected arrow box ------- */
      g.useProgram(P.basic.p);
      gl.set3(P.basic, 'u_color', TP.linkColor);
      for (const lk of this.links) gl.draw(lk.curveVao, g.LINES, lk.curveCount);
      if (app.flags.linkHelpers) {
        for (const lk of this.links) {
          if (lk.pinned) continue;
          gl.draw(lk.coneVao, g.TRIANGLES, lk.coneCount);
        }
        gl.set3(P.basic, 'u_color', TP.arrowPinnedColor);
        for (const lk of this.links) {
          if (!lk.pinned) continue;
          gl.draw(lk.coneVao, g.TRIANGLES, lk.coneCount);
        }
      }
      gl.set3(P.basic, 'u_color', [1, 0.25, 0.25]);
      gl.draw(this.markerVao, g.LINES, 2);
      gl.set3(P.basic, 'u_color', [0.3, 1, 0.3]);
      gl.drawRange(this.markerVao, g.LINES, 2, 2);
      gl.set3(P.basic, 'u_color', [0.3, 0.5, 1]);
      gl.drawRange(this.markerVao, g.LINES, 2, 4);
      if (app.sel && app.sel.kind === 'link') {
        gl.set3(P.basic, 'u_color', [1, 1, 0]);
        gl.draw(app.sel.ref.edgesVao, g.LINES, 24);
      }

      /* -- text labels -------------------------------------------------------- */
      for (const ent of this.textEntities()) {
        const tv = app.textVAO(ent.textKey);
        if (!tv) continue;
        if (ent.glitch) {
          g.useProgram(P.glitch.p);
          gl.setM4(P.glitch, 'u_model', ent.textModel);
          gl.draw(tv.posVao, g.TRIANGLES, tv.count);
          continue;
        }
        g.useProgram(P.text.p);
        gl.setM4(P.text, 'u_mvp', mvp);
        gl.set3(P.text, 'u_camera_pos', camPos);
        gl.set1f(P.text, 'uEm', W.emTopic);
        gl.set1f(P.text, 'uSpec', W.textSpec);
        gl.set1f(P.text, 'uShin', W.textShin);
        gl.setM4(P.text, 'u_model', ent.textModel);
        gl.set3(P.text, 'u_color', ent.textColor);
        gl.draw(tv.vao, g.TRIANGLES, tv.count);
      }

      /* -- Gaussian splats (viewport_splats._paint_splats twin) -------------
       * AFTER every opaque pass: depth-tested, SRC_ALPHA blended, no depth
       * write — nearer opaque geometry occludes them, they blend over what
       * is behind. Nodes draw far-first by centroid (inter-capture ordering
       * quirk, app parity); the coverage attachment feeds the SAO fade. */
      if (this.splats.length) {
        this._paintSplats(mvp, view, camPos, wpx, hpx);
      }
    }

    _paintSplats(mvp, view, camPos, wpx, hpx) {
      const app = this.app, gl = app.gl, g = gl.gl;
      const style = app.meta.style;
      // adaptive quad cap, viewport_splats.py: clip(0.125*vh, 48, 512)
      const maxRadius = Math.min(Math.max(0.125 * hpx, 48.0), 512.0);
      const focal = 0.5 * hpx / Math.tan((style.camera.fov * Math.PI / 180) / 2.0);
      const planes = MM.splat.frustumPlanes(mvp);
      const ordered = this.splats
        .filter((a) => a.kind === 'splat' &&
                       (a.cullable === false ||
                        MM.splat.aabbVisible(a.center, a.half, planes)))
        .map((a) => [a, MM.splat.sortDepth(a.center, view)])
        .sort((p, q) => q[1] - p[1]);                 // far first
      g.enable(g.BLEND);
      g.blendFunc(g.SRC_ALPHA, g.ONE_MINUS_SRC_ALPHA);
      g.depthMask(false);
      g.drawBuffers([g.COLOR_ATTACHMENT0, g.COLOR_ATTACHMENT1]);
      for (const [a] of ordered) {
        a.pg.ensureOrder(app, a.uid || a.name, mvp, view, a.model);
        a.pg.draw(app, view, mvp, a.model, wpx, hpx, focal, camPos, maxRadius,
                  a.tone);
      }
      g.drawBuffers([g.COLOR_ATTACHMENT0]);
      g.depthMask(true);
      g.disable(g.BLEND);                             // app never blends elsewhere
    }

    textEntities() {
      const out = [];
      for (const t of this.topics) {
        if (t.textKey) out.push({ textKey: t.textKey, textModel: t.textModel,
                                  textColor: t.colors.text, glitch: t.glitch });
      }
      for (const a of this.assets) {
        if (a.textKey) out.push({ textKey: a.textKey, textModel: a.textModel,
                                  textColor: a.textColor, glitch: a.glitch });
      }
      return out;
    }

    _lightsTo(prog, lights) {
      const gl = this.app.gl, g = gl.gl;
      g.useProgram(prog.p);
      gl.set1i(prog, 'uPlCount', lights.count);
      g.uniform3fv(prog.uniforms.uPlPos, new Float32Array(lights.pos.flat()));
      g.uniform3fv(prog.uniforms.uPlCol, new Float32Array(lights.col.flat()));
    }

    /* OutlineMixin._paint_selection_mask — solid silhouettes into the mask.
     * R = active pick, G = additional shift-picks; NO depth test, no blend. */
    drawSelectionMask(mvp, ents) {
      const app = this.app, gl = app.gl, g = gl.gl;
      const P = app.progs.mask;
      g.useProgram(P.p);
      gl.setM4(P, 'u_mvp', mvp);
      for (const [kind, ref, active] of ents) {
        gl.set2(P, 'u_slot', active ? [1, 0] : [0, 1]);
        if (kind === 'topic') {
          gl.setM4(P, 'u_model', ref.model);
          gl.draw(app.cubeMaskVao, g.TRIANGLES, 36);
        } else if (kind === 'filler') {
          const q = ref;
          gl.setM4(P, 'u_model', M.trs([q[0], q[1], q[2]], [q[3], q[4], q[5]],
                                       [q[6], q[7], q[8]]));
          gl.draw(app.cubeMaskVao, g.TRIANGLES, 36);
        } else if (kind === 'asset') {
          if (!ref.pg.parts) {
            /* splat: no mesh to silhouette — stroke the oriented world AABB
             * (viewport_outline._mask_asset twin) */
            gl.setM4(P, 'u_model', M.trs(ref.center, ref.rot,
                                         [2 * ref.half[0], 2 * ref.half[1],
                                          2 * ref.half[2]]));
            gl.draw(app.cubeMaskVao, g.TRIANGLES, 36);
            continue;
          }
          gl.setM4(P, 'u_model', ref.model);
          for (const part of ref.pg.parts) {
            g.bindVertexArray(part.maskVao);
            g.drawElements(g.TRIANGLES, part.count, g.UNSIGNED_INT, 0);
            g.bindVertexArray(null);
          }
        }
        /* 'link' keeps its wire box in the scene pass (app parity) */
      }
    }
  }

  MM.scene = { SceneModel, unitCube, bakeCluster, CUBE };
})();

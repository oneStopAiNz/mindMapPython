/* MindMap viewer — boot, post chain, input + read-only navigation.
 * Behaviour mirrors the app: mouse camera (left pan / middle up-down pan /
 * right orbit / wheel dolly / dblclick fly), click select with the
 * Blender-style stroke, 'f' focus tween, 'o' sub-scene switch and the
 * Alt+Left/Home/Right scene history (header pills' keyboard twins). */
(function () {
  'use strict';
  const MM = (window.MM = window.MM || {});
  const M = MM.math;

  class Viewer {
    constructor(canvas) {
      this.canvas = canvas;
      this.gl = new MM.GL(canvas);
      const g = this.gl.gl;
      this.meta = null;
      this.bin = null;
      this.model = null;
      this.sceneKey = null;
      this.back = [];
      this.forward = [];
      this.payloadCache = {};
      this.textCache = {};
      this.flags = { sao: true, linkHelpers: true };
      this.sel = null;
      this.nodesSelected = [];      // (kind, ref) buffer, last two picks
      this.tweens = null;
      this.camera = null;
      this.uTime = 0;
      this.progs = {};
      this.targets = {};
      this.drag = null;
      this._lastFrame = 0;

      /* programs */
      const S = MM.SH;
      const P = this.progs;
      P.lambert = this.gl.program('lambert', S.VERT_LAMBERT, S.FRAG_LAMBERT);
      P.text = this.gl.program('text', S.VERT_LAMBERT, S.FRAG_TEXT);
      P.basic = this.gl.program('basic', S.VERT_BASIC, S.FRAG_BASIC);
      P.ground = this.gl.program('ground', S.VERT_BASIC, S.FRAG_GROUND);
      P.glitch = this.gl.program('glitch', S.VERT_GLITCH, S.FRAG_GLITCH);
      P.tex = this.gl.program('tex', S.VERT_TEX, S.FRAG_TEX);
      P.splat = this.gl.program('splat', S.VERT_SPLAT, S.FRAG_SPLAT);
      P.mask = this.gl.program('mask', S.VERT_MASK, S.FRAG_MASK);
      P.seloutline = this.gl.program('seloutline', S.VERT_QUAD, S.FRAG_SEL_OUTLINE);
      P.sao = this.gl.program('sao', S.VERT_QUAD, S.FRAG_SAO);
      P.blur = this.gl.program('blur', S.VERT_QUAD, S.FRAG_BLUR);
      P.comp = this.gl.program('comp', S.VERT_QUAD, S.FRAG_COMPOSITE);
      P.present = this.gl.program('present', S.VERT_QUAD, S.FRAG_PRESENT);

      /* full-screen quad shared by every post pass */
      this.quadBuf = this.gl.buffer(new Float32Array([-1, -1, 3, -1, -1, 3]));
      for (const k of ['seloutline', 'sao', 'blur', 'comp', 'present']) {
        this['quad_' + k] = this.gl.vao(P[k], { in_xy: [this.quadBuf, 2] });
      }
      this._initQuadUniforms();

      /* shared unit cubes per consumer program */
      const cubeVBO = this.gl.buffer(MM.scene.CUBE.pos);
      const cubeNBO = this.gl.buffer(MM.scene.CUBE.nor);
      this.cubeVao = this.gl.vao(P.lambert, { in_position: [cubeVBO, 3],
                                              in_normal: [cubeNBO, 3] });
      this.cubeOnlyVao = this.gl.vao(P.glitch, { in_position: [cubeVBO, 3] });
      this.cubeMaskVao = this.gl.vao(P.mask, { in_position: [cubeVBO, 3] });
    }

    _initQuadUniforms() {
      const P = this.progs, gl = this.gl;
      gl.set1i(P.seloutline, 'uScene', 0);
      gl.set1i(P.seloutline, 'uSel', 1);
      gl.set1i(P.sao, 'uDepth', 0);
      gl.set1i(P.blur, 'uDiffuse', 0);
      gl.set1i(P.blur, 'uDepth', 1);
      gl.set1i(P.comp, 'uColor', 0);
      gl.set1i(P.comp, 'uMask', 1);
      gl.set1i(P.comp, 'uCov', 2);
      gl.set1i(P.present, 'uTex', 0);
    }

    /* ------------------------------------------------------------- boot */
    async boot() {
      const { meta, bin } = await MM.payload.loadPayload(
        (f, msg) => this.bootProgress(f, msg));
      this.meta = meta;
      this.bin = bin;
      const style = meta.style;
      this.style = style;
      this.flags = { sao: true, linkHelpers: true, screenPan: false,
                     ...meta.flags };
      this.camera = new MM.camera.OrbitCamera(style);
      this.tweens = new MM.camera.TweenSystem();
      this.walk = new MM.walk.WalkController(this);
      this.loadScene(meta.root, { initial: true });
      this.wireInput();
      this.status('viewer ready — click a node, then f / o; right-drag orbits; ' +
                  '/ walks (Ctrl+double-click a splat to pivot + walk to it)');
      requestAnimationFrame((t) => this.frame(t));
    }

    /* ------------------------------------------------------------ scenes */
    loadScene(key, opts) {
      opts = opts || {};
      const d = this.meta.scenes[key];
      if (!d) { this.status('scene "' + key + '" is not embedded'); return false; }
      if (!this.model || this.sceneKey !== key) {
        if (!this._models) this._models = {};
        if (!this._models[key]) this._models[key] = new MM.scene.SceneModel(this, key);
        this.model = this._models[key];
      }
      this.sceneKey = key;
      this.sel = null;
      this.nodesSelected = [];
      const cam = d.camera;
      this.camera.setState(cam.position, cam.target);
      this.tweens.camera = null;
      document.getElementById('mm-scene').textContent =
        d.name + (d.recreated ? ' (recreated)' : '');
      this.closeLightbox();
      this.updateStrip();
      if (!opts.initial) this.status('opened sub-scene ' + d.name);
      return true;
    }

    openSubscene(entity) {
      /* SubSceneMixin.act_subscene, read-only form: linked -> load; missing
         link -> status hint (creating scenes is an edit, not exported). */
      const label = (entity.message || entity.name || entity.uid || 'selection')
        .split('\n')[0];
      if (!entity.subKey) {
        this.status("o: '" + label + "' has no sub-scene (creating one is " +
                    'an edit — open the app for that)');
        return;
      }
      if (!this.meta.scenes[entity.subKey]) {
        this.status("o: sub-scene '" + entity.subKey + "' is not embedded");
        return;
      }
      this.back.push(this.sceneKey);
      if (this.back.length > 24) this.back.shift();
      this.forward = [];
      this.loadScene(entity.subKey);
    }

    navBack() {
      if (!this.back.length) {
        if (this.sceneKey === this.meta.root) {
          this.status('already at scene home');
          return;
        }
        /* safety net: always reachable upward, even without history */
        this.forward.push(this.sceneKey);
        this.loadScene(this.meta.root, { initial: true });
        this.status('scene home');
        return;
      }
      this.forward.push(this.sceneKey);
      this.loadScene(this.back.pop(), { initial: true });
      this.status('scene back — ' + (this.meta.scenes[this.sceneKey] || {}).name);
    }
    navForward() {
      if (!this.forward.length) { this.status('no scene forward'); return; }
      this.back.push(this.sceneKey);
      this.loadScene(this.forward.pop(), { initial: true });
      this.status('scene forward');
    }
    navHome() {
      if (this.sceneKey === this.meta.root) {
        this.status('already at scene home');
        return;
      }
      this.back.push(this.sceneKey);
      this.loadScene(this.meta.root, { initial: true });
      this.status('scene home');
    }

    /* --------------------------------------------------------- selection */
    applyPick(sel) {
      const prev = this.nodesSelected;
      let entry = sel ? { kind: sel.kind, ref: sel.ref } : null;
      if (entry) {
        const shift = this._shiftDown;
        if (shift) {
          const list = prev.filter((e) => e.ref !== entry.ref);
          list.push(entry);
          this.nodesSelected = list.slice(-2);
        } else {
          this.nodesSelected = entry ? [entry] : [];
        }
        this.sel = entry;
      } else {
        this.nodesSelected = [];
        this.sel = null;
      }
      const label = this.selectionLabel(sel);
      if (label) this.status(label);
      this.closeLightbox();
      this.updateStrip();
    }

    metaSuffix(r) {
      /* io/entity_meta badge for a node's knowledge fields (exported additive). */
      const bits = [];
      const notes = r.notes || [], tags = r.tags || [], docs = r.documents || [];
      if (notes.length) bits.push(notes.length + ' note' + (notes.length === 1 ? '' : 's'));
      if (tags.length) bits.push(tags.slice(0, 3).map(t => '#' + t).join(' ') + (tags.length > 3 ? ' …' : ''));
      if (docs.length) bits.push(docs.length + ' doc' + (docs.length === 1 ? '' : 's'));
      return bits.length ? '  |  ' + bits.join(' · ') : '';
    }

    selectionLabel(sel) {
      if (!sel) return 'deselected';
      const r = sel.ref;
      const imgs = (sel.kind === 'topic' || sel.kind === 'asset')
        ? this.imagesFor(String(r.uid || '')) : [];
      const hint = imgs.length ? '  [i ' + imgs.length + ']' : '';
      if (sel.kind === 'topic') {
        return 'selected ' + ((r.message || '').split('\n')[0] || r.uid) +
          (r.subKey ? '  [o -> ' + r.subKey + ']' : '') + hint + this.metaSuffix(r);
      }
      if (sel.kind === 'asset') return 'selected ' +
        (r.kind === 'splat' ? 'splat ' : 'asset ') + r.name +
        (r.subKey ? '  [o -> ' + r.subKey + ']' : '') + hint + this.metaSuffix(r);
      if (sel.kind === 'link') return 'selected link arrow ' + r.a + ' -> ' + r.b;
      return 'selected filler cube';
    }

    /* entities to outline: active pick + buffered shift-picks (last two) */
    outlineEntities() {
      const out = [];
      const seen = new Set();
      if (this.sel) {
        out.push([this.sel.kind, this.sel.ref, true]);
        seen.add(this.sel.ref);
      }
      for (const e of this.nodesSelected) {
        if (seen.has(e.ref) || e === this.sel) continue;
        seen.add(e.ref);
        out.push([e.kind, e.ref, false]);
      }
      return out;
    }

    /* ------------------------------------------------------------- frame */
    frame(t) {
      const dt = this._lastFrame ? Math.min(t - this._lastFrame, 100) : 16;
      this._lastFrame = t;
      if (this.walk && this.walk.active) this.walk.step(Math.min(dt, 50) / 1000);
      if (this.tweens.tick(dt) || this._dirty) {
        this._dirty = false;
      }
      if (this.model && this.hasGlitch()) this.uTime += this.style.world.uTimeStep;
      this.render();
      requestAnimationFrame((tt) => this.frame(tt));
    }

    hasGlitch() {
      if (!this.model) return false;
      return this.model.topics.some((x) => x.glitch) ||
        this.model.assets.some((x) => x.glitch);
    }

    render() {
      if (!this.model) return;
      const g = this.gl.gl, style = this.style, W = style.world;
      const dpr = window.devicePixelRatio || 1;
      const w = Math.max(Math.floor(this.canvas.clientWidth * dpr), 8);
      const h = Math.max(Math.floor(this.canvas.clientHeight * dpr), 8);
      if (this.canvas.width !== w || this.canvas.height !== h) {
        this.canvas.width = w; this.canvas.height = h;
        this._ensureTargets(w, h);
      }
      this._ensureTargets(w, h);

      /* -- scene pass into the RT (clear like the app: black, depth 1) ------ */
      g.bindFramebuffer(g.FRAMEBUFFER, this.targets.rt.fbo);
      g.viewport(0, 0, w, h);
      g.drawBuffers([g.COLOR_ATTACHMENT0]);
      g.clearColor(...W.background, 1);
      g.depthMask(true);
      g.clear(g.COLOR_BUFFER_BIT | g.DEPTH_BUFFER_BIT);
      if (this.targets.rt.covTex) {
        /* splat coverage starts at zero (viewport_paint._rt_cov_clear twin).
         * clearBufferfv zeroes ONE attachment directly — drawBuffers must
         * stay contiguous from 0 in WebGL2, so the old [COLOR_ATTACHMENT1]
         * swap is an INVALID_OPERATION no-op. */
        g.clearBufferfv(g.COLOR, 1, new Float32Array([0, 0, 0, 0]));
      }
      g.enable(g.DEPTH_TEST);
      g.disable(g.BLEND);

      const proj = M.perspective(style.camera.fov, w / h,
                                 style.camera.near, style.camera.far);
      const eye = this.camera.position();
      const view = M.lookAt(eye, this.camera.target);
      const mvp = M.mul(proj, view);
      this.model.drawScene(mvp, view, eye, w, h);

      /* -- selection mask pass (no depth, no blend — mask slots per channel) */
      g.bindFramebuffer(g.FRAMEBUFFER, this.targets.sel.fbo);
      g.disable(g.DEPTH_TEST);
      g.disable(g.BLEND);
      g.clearColor(0, 0, 0, 0);
      g.clear(g.COLOR_BUFFER_BIT);
      const ents = this.outlineEntities().filter((e) => e[0] !== 'link');
      if (ents.length) this.model.drawSelectionMask(mvp, ents);
      g.enable(g.DEPTH_TEST);

      /* -- post chain (viewport_postfx._paint_post, same FBO routing) ------- */
      const S = style.sao;
      if (this.flags.sao) {
        g.disable(g.DEPTH_TEST);
        this._runSao(w, h, proj);
        g.enable(g.DEPTH_TEST);
      }
      /* composite (beauty + AO mask) -> blur_rt */
      g.depthMask(false);
      g.bindFramebuffer(g.FRAMEBUFFER, this.targets.blur.fbo);
      g.clearColor(0, 0, 0, 1);
      g.clear(g.COLOR_BUFFER_BIT);
      g.useProgram(this.progs.comp.p);
      g.activeTexture(g.TEXTURE0); g.bindTexture(g.TEXTURE_2D, this.targets.rt.tex);
      g.activeTexture(g.TEXTURE1); g.bindTexture(g.TEXTURE_2D, this.targets.sao.tex);
      g.activeTexture(g.TEXTURE2);
      g.bindTexture(g.TEXTURE_2D, this.targets.rt.covTex || this.targets.sao.tex);
      this.gl.set1f(this.progs.comp, 'uUseMask', this.flags.sao ? 1.0 : 0.0);
      this.gl.draw(this.quad_comp, g.TRIANGLES, 3);

      /* sel outline (composite + mask) -> final */
      g.bindFramebuffer(g.FRAMEBUFFER, this.targets.final.fbo);
      g.activeTexture(g.TEXTURE0); g.bindTexture(g.TEXTURE_2D, this.targets.blur.tex);
      g.activeTexture(g.TEXTURE1); g.bindTexture(g.TEXTURE_2D, this.targets.sel.tex);
      g.useProgram(this.progs.seloutline.p);
      this.gl.set2(this.progs.seloutline, 'uTexel', [1 / w, 1 / h]);
      this.gl.set1f(this.progs.seloutline, 'uThick', style.outline.strokePx);
      this.gl.set3(this.progs.seloutline, 'uActive', style.outline.active);
      this.gl.set3(this.progs.seloutline, 'uExtra', style.outline.extra);
      this.gl.draw(this.quad_seloutline, g.TRIANGLES, 3);

      /* present: final -> screen */
      g.bindFramebuffer(g.FRAMEBUFFER, null);
      g.viewport(0, 0, this.canvas.width, this.canvas.height);
      g.disable(g.DEPTH_TEST);
      g.activeTexture(g.TEXTURE0); g.bindTexture(g.TEXTURE_2D, this.targets.final.tex);
      g.useProgram(this.progs.present.p);
      this.gl.draw(this.quad_present, g.TRIANGLES, 3);
      g.enable(g.DEPTH_TEST);
      g.depthMask(true);
    }

    _runSao(w, h, proj) {
      const g = this.gl.gl, gl = this.gl, S = this.style.sao, C = this.style.camera;
      const cutoff = S.blurDepthCutoff * (C.far - C.near);
      /* SAO mask from depth -> sao_rt */
      gl.bindFBOClear(this.targets.sao, [1, 1, 1, 1]);
      g.useProgram(this.progs.sao.p);
      g.activeTexture(g.TEXTURE0); g.bindTexture(g.TEXTURE_2D, this.targets.rt.depthTex);
      gl.setM4(this.progs.sao, 'uProj', proj);
      gl.setM4(this.progs.sao, 'uInvProj', M.invert(proj));
      gl.set1f(this.progs.sao, 'uNear', C.near);
      gl.set1f(this.progs.sao, 'uFar', C.far);
      gl.set2(this.progs.sao, 'uSize', [w, h]);
      gl.set1f(this.progs.sao, 'uScale', S.scale);
      gl.set1f(this.progs.sao, 'uIntensity', S.intensity);
      gl.set1f(this.progs.sao, 'uBias', S.bias);
      gl.set1f(this.progs.sao, 'uKernelRadius', S.kernelRadius);
      gl.draw(this.quad_sao, g.TRIANGLES, 3);
      /* vertical blur (sao -> blur) then horizontal (blur -> sao) */
      this._blurPass(this.progs.blur, this.targets.sao.tex, this.targets.blur,
                     this.style.sao.blurOffsetsV, w, h, cutoff);
      this._blurPass(this.progs.blur, this.targets.blur.tex, this.targets.sao,
                     this.style.sao.blurOffsetsH, w, h, cutoff);
    }

    _blurPass(prog, srcTex, dst, offsets, w, h, cutoff) {
      const g = this.gl.gl, gl = this.gl, C = this.style.camera;
      gl.bindFBOClear(dst, [1, 1, 1, 1]);
      g.useProgram(prog.p);
      g.activeTexture(g.TEXTURE0); g.bindTexture(g.TEXTURE_2D, srcTex);
      g.activeTexture(g.TEXTURE1); g.bindTexture(g.TEXTURE_2D, this.targets.rt.depthTex);
      gl.set2(prog, 'uSize', [w, h]);
      gl.set1f(prog, 'uNear', C.near);
      gl.set1f(prog, 'uFar', C.far);
      gl.set1f(prog, 'uDepthCutoff', cutoff);
      g.uniform2fv(prog.uniforms.uOffsets, new Float32Array(offsets.flat()));
      gl.draw(this.quad_blur, g.TRIANGLES, 3);
    }

    _ensureTargets(w, h) {
      if (this._rtSize === w + 'x' + h) return;
      const gl = this.gl;
      for (const key of ['rt', 'sao', 'blur', 'final', 'sel']) {
        gl.releaseTarget(this.targets[key]);
      }
      this.targets.rt = gl.target(w, h, { depth: true, cov: true });
      this.targets.sao = gl.target(w, h, {});
      this.targets.blur = gl.target(w, h, {});
      this.targets.final = gl.target(w, h, {});
      /* 2-channel mask, CLAMPed (phantom-edge stroke quirk, Functions §13) */
      this.targets.sel = gl.target(w, h, { channels: 2, clamp: true });
      this._rtSize = w + 'x' + h;
    }

    /* ------------------------------------------------------------- input */
    wireInput() {
      const cv = this.canvas;
      cv.addEventListener('contextmenu', (e) => e.preventDefault());
      cv.addEventListener('pointerdown', (e) => this.onPointerDown(e));
      window.addEventListener('pointermove', (e) => this.onPointerMove(e));
      window.addEventListener('pointerup', (e) => this.onPointerUp(e));
      cv.addEventListener('wheel', (e) => this.onWheel(e), { passive: false });
      cv.addEventListener('dblclick', (e) => this.onDblClick(e));
      window.addEventListener('keydown', (e) => this.onKey(e));
      window.addEventListener('keyup', (e) => this.onKeyUp(e));
      this._blurSetupFix();
      this.wireImages();
    }

    /* pointer lock while walking = the app's cursor-warp look (the walker owns
     * the gaze; the pointer never runs out at the window edge). Optional:
     * movementX/Y still accumulate without it. */
    lookLock(on) {
      try {
        if (on) {
          const p = this.canvas.requestPointerLock
            ? this.canvas.requestPointerLock() : null;
          if (p && p.catch) p.catch(() => {});
        } else if (document.pointerLockElement === this.canvas) {
          document.exitPointerLock();
        }
      } catch (e) { /* look degrades to drag deltas */ }
    }

    _blurSetupFix() {
      /* the blur program is shared; weights upload once, offsets per pass */
      const g = this.gl.gl, prog = this.progs.blur;
      g.useProgram(prog.p);
      g.uniform1fv(prog.uniforms.uWeights, new Float32Array(this.style.sao.blurWeights));
    }

    css(e) {
      const r = this.canvas.getBoundingClientRect();
      return [e.clientX - r.left, e.clientY - r.top];
    }

    onPointerDown(e) {
      this.canvas.focus();
      this._shiftDown = e.shiftKey;
      const [x, y] = this.css(e);
      this.drag = { button: e.button, x, y, moved: 0 };
      if (this.walk && this.walk.active) {
        if (e.button === 2) { this.lookLock(true); return; }  // look, not orbit
        if (e.button === 0 && e.ctrlKey && this.pivotSplatAt(x, y)) {
          this.drag = null;                    // the pivot gesture consumed it
          return;
        }
      }
      if (e.button === 0) {
        const hit = MM.pick.pick(this.model, this.camera, this.style, x, y,
                                 this.canvas.clientWidth, this.canvas.clientHeight,
                                 this.flags.linkHelpers, this._splatFocal());
        this.applyPick(hit);
      }
    }

    onPointerMove(e) {
      if (!this.drag) return;
      const [x, y] = this.css(e);
      const dx = x - this.drag.x, dy = y - this.drag.y;
      this.drag.x = x; this.drag.y = y;
      this.drag.moved += Math.abs(dx) + Math.abs(dy);
      const H = this.canvas.clientHeight;
      if (this.drag.button === 2) {
        if (this.walk && this.walk.active) {
          const lk = document.pointerLockElement === this.canvas;
          this.walk.lookPixels(lk ? (e.movementX || 0) : dx,
                               lk ? (e.movementY || 0) : dy);
        } else {
          this.camera.orbit(dx, dy, H);
        }
      }
      else if (this.drag.button === 0) this.camera.pan(dx, dy, H);
      else if (this.drag.button === 1) this.camera.panVertical(dy, H);
    }

    onPointerUp(e) {
      if (this.drag && this.drag.button === 2 && this.walk && this.walk.active) {
        this.lookLock(false);
      }
      this.drag = null;
      this._shiftDown = false;
    }

    onWheel(e) {
      e.preventDefault();
      const unit = e.deltaMode === 1 ? 120 : e.deltaMode === 2 ? this.canvas.clientHeight : 1;
      let d = e.deltaY * unit;
      d = M.clamp(d, -480, 480);
      if (this.walk && this.walk.active) { this.walk.speedStep(d > 0 ? -1 : 1); return; }
      this.camera.wheelDolly(d);
    }

    onDblClick(e) {
      const [x, y] = this.css(e);
      /* Ctrl+double-click: the walk-mode splat gesture — entering walk first
       * when idle (the app needs walk for it; the viewer exposes it directly,
       * Functions §6.13) */
      if (e.ctrlKey && this.splatPivotGesture(x, y)) { e.preventDefault(); return; }
      const hit = MM.pick.pick(this.model, this.camera, this.style, x, y,
                               this.canvas.clientWidth, this.canvas.clientHeight,
                               this.flags.linkHelpers, this._splatFocal());
      if (!hit) return;                 /* ground marker moves are edits */
      this.applyPick(hit);
      const dest = MM.pick.selTopCenter(hit);
      if (dest) {
        if (this.walk && this.walk.active) this.walk.exit();  /* rig hands over */
        MM.camera.flyTo(this.camera, this.tweens, this.style, dest,
                        this.style.tween.dblclickMs);
        this.status('fly-to ' + (this.selectionLabel(hit) || ''));
      }
    }

    /* the Ctrl+click half of the gesture: pick the splat face under the cursor
     * (viewport_splat_pick.pivot_splat_at twin — no helper floats here, the
     * viewer has no edit state; the pivot alone drives the exit re-anchor). */
    pivotSplatAt(x, y) {
      const r = MM.pick.ray(this.camera, this.style, x, y,
                            this.canvas.clientWidth, this.canvas.clientHeight);
      if (!r) return false;
      const hit = MM.splat.pickSplat(this.model.splats, r.o, r.d, this._splatFocal());
      if (!hit) return false;
      const px = hit.point[0], py = hit.point[1], pz = hit.point[2];
      this.walk.pivot = [px, py, pz];
      this.walk.pivotNormal = hit.normal;
      const s = this.splatScreenPx(hit.point);
      const off = s ? Math.hypot(s[0] - x, s[1] - y) : 0;
      this.status('splat pivot (' + px.toFixed(1) + ', ' + py.toFixed(1) +
                  ', ' + pz.toFixed(1) + ') · ' + off.toFixed(1) +
                  ' px from cursor · orbit centres here when walk ends');
      return true;
    }

    splatPivotGesture(x, y) {
      const wasActive = this.walk.active;
      if (!wasActive) this.walk.enter();
      if (!this.pivotSplatAt(x, y)) {
        if (!wasActive) this.walk.exit();       // a miss falls through to fly
        return false;
      }
      const w = this.walk;
      /* pivot clearly above/below the eye -> square up on the face normal */
      const n = w.pivot && Math.abs(w.pivot[1] - w.eye[1]) >= MM.walk.WALK_TO_RISE
        ? this.approachNormal(x, y) : null;
      w.walkToPoint(w.pivot, n);
      this.status('walk: turning to the splat pivot and walking there — ' +
                  'any movement key takes over');
      return true;
    }

    /* _approach_normal twin: horizontal viewer-side direction at the pivot —
     * the splat's thin axis when wall-like, else the reverse pick ray; None
     * when (nearly) vertical (a floor facet has no face to square up to). */
    approachNormal(x, y) {
      let hx, hz;
      const n = this.walk.pivotNormal;
      if (!n) {
        const r = MM.pick.ray(this.camera, this.style, x, y,
                              this.canvas.clientWidth, this.canvas.clientHeight);
        if (!r) return null;
        hx = -r.d[0]; hz = -r.d[2];
      } else { hx = n[0]; hz = n[2]; }
      const hl = Math.hypot(hx, hz);
      return hl < 0.2 ? null : [hx / hl, 0.0, hz / hl];
    }

    /* the pick uses the same device-pixel focal as the splat paint pass */
    _splatFocal() {
      return 0.5 * Math.max(this.canvas.height, 1) /
             Math.tan((this.style.camera.fov * Math.PI / 180) / 2.0);
    }

    /* _splat_screen_px twin (status read-out only): world point -> CSS px */
    splatScreenPx(p) {
      const C = this.style.camera;
      const w = Math.max(this.canvas.clientWidth, 1);
      const h = Math.max(this.canvas.clientHeight, 1);
      const proj = M.perspective(C.fov, w / h, C.near, C.far);
      const view = M.lookAt(this.camera.position(), this.camera.target);
      const clip = M.mulV4(M.mul(proj, view), [p[0], p[1], p[2], 1.0]);
      if (!clip || !isFinite(clip[3]) || Math.abs(clip[3]) < 1e-9) return null;
      const ndc = [clip[0] / clip[3], clip[1] / clip[3], clip[2] / clip[3]];
      return [(ndc[0] + 1) / 2 * w, (1 - ndc[1]) / 2 * h];
    }

    onKey(e) {
      const k = e.key.toLowerCase();
      if (this.lb && this.lb.open) { this.lightboxKey(e); return; }
      const walking = this.walk && this.walk.active;
      if (k === '/' && !e.ctrlKey && !e.altKey && !e.metaKey) {
        e.preventDefault(); this.walk.toggle(); return;
      }
      if (walking) {
        /* app parity: the walker shadows ITS keys only — Esc exits walk (one
         * extra press closes a modal afterwards), f/o/h stay answered, and a
         * fly tween started from them disarms the walker next tick. */
        if (e.key === 'Escape') { e.preventDefault(); this.walk.exit(); return; }
        const mv = MM.walk.MOVE_KEYS[k];
        if (mv) { e.preventDefault(); this.walk.keyDown(mv); return; }
        if (!e.ctrlKey && !e.altKey && !e.metaKey &&
            (e.key === '+' || e.key === '=' || e.key === '-' || e.key === '_')) {
          e.preventDefault();
          this.walk.speedStep((e.key === '+' || e.key === '=') ? 1 : -1);
          return;
        }
      }
      if (e.altKey && e.key === 'ArrowLeft') { e.preventDefault(); this.navBack(); return; }
      if (e.altKey && e.key === 'ArrowRight') { e.preventDefault(); this.navForward(); return; }
      if (e.altKey && (e.key === 'Home')) { e.preventDefault(); this.navHome(); return; }
      if (e.key === 'Backspace' || e.key === 'Escape') {
        e.preventDefault(); this.navBack(); return;       /* up out of a sub-scene */
      }
      if (k === 'h') { this.toggleHelp(); return; }
      if (k === 'f') { this.focusSelection(); return; }
      if (k === 'i') { this.openImages(); return; }
      if (k === 'o') { this.openSelectionSubscene(); return; }
    }

    onKeyUp(e) {
      if (this.walk && this.walk.active) {
        const mv = MM.walk.MOVE_KEYS[e.key.toLowerCase()];
        if (mv) this.walk.keyUp(mv);
      }
    }

    focusSelection() {
      if (!this.sel) { this.status('f: nothing selected'); return; }
      const c = MM.pick.selCenter(this.sel);
      if (!c) { this.status('f: selection has no position'); return; }
      MM.camera.flyTo(this.camera, this.tweens, this.style, c,
                      this.style.tween.focusMs);
      this.status('focus ' + (this.selectionLabel(this.sel) || '') +
                  ' (pose applied)');
    }

    openSelectionSubscene() {
      if (!this.sel) {
        this.status('o: select a topic or asset first ' +
                    "(sub-scenes link from either)");
        return;
      }
      if (this.sel.kind !== 'topic' && this.sel.kind !== 'asset') {
        this.status('o: select a topic or asset first ' +
                    "(sub-scenes link from either)");
        return;
      }
      this.openSubscene(this.sel.ref);
    }

    toggleHelp() {
      const el = document.getElementById('mm-help');
      el.style.display = el.style.display === 'none' ? 'block' : 'none';
    }

    /* ------------------------------------------------ gallery attachments
     * Images attached to topics/assets (Functions.md §6.12) ride in the bin
     * as original picture bytes, keyed by owner uid. The selection's set
     * shows as a thumbnail strip; 'i' (or a thumbnail click) opens the
     * lightbox with the gallery canvas controls: wheel zoom at cursor, drag
     * pan, +/- step, 0 fit, 1 1:1, arrows browse, Esc closes. */
    entityUid() {
      const e = this.sel;
      if (!e || (e.kind !== 'topic' && e.kind !== 'asset')) return null;
      return String(e.ref.uid || '') || null;
    }

    imagesFor(uid) {
      return (this.meta && this.meta.images && uid && this.meta.images[uid]) || [];
    }

    imgURL(item) {
      if (!item._url) {
        const bytes = this.bin.raw(item.img);
        item._url = URL.createObjectURL(
          new Blob([bytes], { type: item.img.mime || 'image/png' }));
      }
      return item._url;
    }

    updateStrip() {
      const strip = document.getElementById('mm-strip');
      if (!strip) return;
      const items = this.imagesFor(this.entityUid());
      strip.innerHTML = '';
      if (!items.length) { strip.style.display = 'none'; return; }
      const label = document.createElement('span');
      label.textContent = items.length + ' image' + (items.length > 1 ? 's' : '') + '  [i]';
      strip.appendChild(label);
      items.forEach((it, idx) => {
        const th = document.createElement('img');
        th.src = this.imgURL(it);
        th.title = (it.title || '') + (it.tags && it.tags.length ? '  ·  ' + it.tags.join(', ') : '');
        th.addEventListener('click', () => this.openLightbox(items, idx));
        strip.appendChild(th);
      });
      strip.style.display = 'flex';
    }

    openImages() {
      const uid = this.entityUid();
      if (!uid) { this.status('i: select a topic or asset first'); return; }
      const items = this.imagesFor(uid);
      if (!items.length) { this.status('i: this selection has no attached images'); return; }
      this.openLightbox(items, 0);
    }

    openLightbox(items, idx) {
      const lb = document.getElementById('mm-lb');
      if (!lb) return;
      this.lb = this.lb || {
        open: false, items: [], idx: 0, scale: 1, tx: 0, ty: 0,
        el: lb, img: document.getElementById('mm-lbimg'),
        cap: document.getElementById('mm-lbcap'), dragging: false,
      };
      this.lb.items = items;
      this.lb.open = true;
      lb.style.display = 'flex';
      this.lbShow(idx);
    }

    lbShow(idx) {
      const lb = this.lb, n = lb.items.length;
      if (!n) { this.closeLightbox(); return; }
      lb.idx = ((idx % n) + n) % n;
      const it = lb.items[lb.idx];
      lb.img.src = this.imgURL(it);
      lb.cap.textContent = (it.title || 'image') + '  ·  ' + (lb.idx + 1) + '/' + n +
        (it.tags && it.tags.length ? '  ·  ' + it.tags.join(', ') : '');
      lb.img.onload = () => this.lbFit();
      if (lb.img.complete && lb.img.naturalWidth) this.lbFit();
    }

    lbFit() {
      const lb = this.lb;
      if (!lb || !lb.open || !lb.img.naturalWidth) return;
      const box = lb.el.getBoundingClientRect();
      const s = Math.min((box.width - 90) / lb.img.naturalWidth,
                         (box.height - 130) / lb.img.naturalHeight, 1);
      lb.scale = s;
      lb.tx = (box.width - lb.img.naturalWidth * s) / 2;
      lb.ty = (box.height - lb.img.naturalHeight * s) / 2;
      this.lbApply();
    }

    lbZoom(factor, cx, cy) {
      const lb = this.lb;
      if (!lb || !lb.open) return;
      const s2 = Math.max(0.05, Math.min(24, lb.scale * factor));
      factor = s2 / lb.scale;
      lb.tx = cx - (cx - lb.tx) * factor;
      lb.ty = cy - (cy - lb.ty) * factor;
      lb.scale = s2;
      this.lbApply();
    }

    lbApply() {
      const lb = this.lb;
      lb.img.style.transformOrigin = '0 0';
      lb.img.style.transform =
        'translate(' + lb.tx + 'px,' + lb.ty + 'px) scale(' + lb.scale + ')';
    }

    lightboxKey(e) {
      const lb = this.lb;
      if (e.key === 'Escape') { e.preventDefault(); this.closeLightbox(); return; }
      if (e.key === 'ArrowLeft') { e.preventDefault(); this.lbShow(lb.idx - 1); return; }
      if (e.key === 'ArrowRight') { e.preventDefault(); this.lbShow(lb.idx + 1); return; }
      if (e.key === '0') { e.preventDefault(); this.lbFit(); return; }
      if (e.key === '1') {
        e.preventDefault();
        const box = lb.el.getBoundingClientRect();
        lb.scale = 1;
        lb.tx = (box.width - lb.img.naturalWidth) / 2;
        lb.ty = (box.height - lb.img.naturalHeight) / 2;
        this.lbApply();
        return;
      }
      if (e.key === '+' || e.key === '=') {
        e.preventDefault();
        const box = lb.el.getBoundingClientRect();
        this.lbZoom(1.25, box.width / 2, box.height / 2);
        return;
      }
      if (e.key === '-' || e.key === '_') {
        e.preventDefault();
        const box = lb.el.getBoundingClientRect();
        this.lbZoom(1 / 1.25, box.width / 2, box.height / 2);
      }
    }

    closeLightbox() {
      const lb = this.lb;
      if (!lb) return;
      lb.open = false;
      lb.el.style.display = 'none';
    }

    wireImages() {
      const lb = document.getElementById('mm-lb');
      if (!lb) return;
      lb.style.display = 'none';
      const img = document.getElementById('mm-lbimg');
      lb.addEventListener('wheel', (e) => {
        if (!this.lb || !this.lb.open) return;
        e.preventDefault();
        const r = lb.getBoundingClientRect();
        this.lbZoom(e.deltaY < 0 ? 1.15 : 1 / 1.15,
                    e.clientX - r.left, e.clientY - r.top);
      }, { passive: false });
      lb.addEventListener('pointerdown', (e) => {
        if (!this.lb || !this.lb.open) return;
        if (e.target === img) {
          this.lb.dragging = [e.clientX - this.lb.tx, e.clientY - this.lb.ty];
          lb.setPointerCapture(e.pointerId);
        } else if (e.target === lb || e.target.id === 'mm-lbcap' ||
                   e.target.id === 'mm-lbhint') {
          this.closeLightbox();
        }
      });
      lb.addEventListener('pointermove', (e) => {
        if (!this.lb || !this.lb.dragging) return;
        this.lb.tx = e.clientX - this.lb.dragging[0];
        this.lb.ty = e.clientY - this.lb.dragging[1];
        this.lbApply();
      });
      lb.addEventListener('pointerup', () => { if (this.lb) this.lb.dragging = false; });
    }

    /* -------------------------------------------------------------- misc */
    status(msg) {
      const el = document.getElementById('mm-status');
      if (el) el.textContent = msg;
    }

    bootProgress(frac, msg) {
      const el = document.getElementById('mm-bootmsg');
      if (el) el.textContent = msg + ' (' + Math.round(frac * 100) + '%)';
    }

    /* baked text mesh -> VAOs cached app-wide (per-message dedupe) */
    textVAO(key) {
      if (this.textCache[key]) return this.textCache[key];
      const mesh = this.meta.texts[key];
      if (!mesh) return null;
      const pos = this.gl.buffer(this.bin.floats(mesh.pos));
      const nor = this.gl.buffer(this.bin.floats(mesh.nor));
      const vao = this.gl.vao(this.progs.text, { in_position: [pos, 3],
                                                 in_normal: [nor, 3] });
      const posVao = this.gl.vao(this.progs.glitch, { in_position: [pos, 3] });
      const rec = { vao, posVao, count: mesh.pos.n / 12 };
      this.textCache[key] = rec;
      return rec;
    }
  }

  /* bindFBOClear helper on GL */
  MM.GL.prototype.bindFBOClear = function (t, rgba) {
    const g = this.gl;
    this.gl.bindFramebuffer(this.gl.FRAMEBUFFER, t.fbo);
    this.gl.viewport(0, 0, t.w, t.h);
    this.gl.clearColor(rgba[0], rgba[1], rgba[2], rgba[3]);
    this.gl.clear(this.gl.COLOR_BUFFER_BIT);
  };

  /* -------------------------------------------------------------- launch */
  window.addEventListener('DOMContentLoaded', () => {
    const boot = document.getElementById('mm-boot');
    const canvas = document.getElementById('mm-canvas');
    const v = new Viewer(canvas);
    MM.viewer = v;
    v.boot().then(() => {
      boot.style.display = 'none';
      canvas.focus();
    }).catch((err) => {
      const el = document.getElementById('mm-bootmsg');
      el.textContent = 'Export failed to open: ' + (err && err.message || err);
      el.style.color = '#ff8a8a';
    });
  });
})();

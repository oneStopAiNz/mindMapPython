/* MindMap viewer — WebGL2 plumbing (programs, VAOs, textures, FBOs). */
(function () {
  'use strict';
  const MM = (window.MM = window.MM || {});

  class GL {
    constructor(canvas) {
      const gl = canvas.getContext('webgl2', {
        antialias: false, alpha: false, depth: true, stencil: false,
        premultipliedAlpha: false, preserveDrawingBuffer: false,
      });
      if (!gl) throw new Error('WebGL2 is not available in this browser');
      this.gl = gl;
      this.programs = {};
      gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false);   // GL bottom-up like the app
      gl.disable(gl.BLEND);                            // app never blends scene passes
      gl.enable(gl.DEPTH_TEST);
      gl.clearColor(0, 0, 0, 1);
    }

    /* ------------------------------------------------------------ programs */
    program(name, vsSrc, fsSrc) {
      if (this.programs[name]) return this.programs[name];
      const gl = this.gl;
      const compile = (type, src) => {
        const s = gl.createShader(type);
        gl.shaderSource(s, src);
        gl.compileShader(s);
        if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) {
          throw new Error(name + ' shader: ' + gl.getShaderInfoLog(s));
        }
        return s;
      };
      const p = gl.createProgram();
      gl.attachShader(p, compile(gl.VERTEX_SHADER, vsSrc));
      gl.attachShader(p, compile(gl.FRAGMENT_SHADER, fsSrc));
      gl.linkProgram(p);
      if (!gl.getProgramParameter(p, gl.LINK_STATUS)) {
        throw new Error(name + ' link: ' + gl.getProgramInfoLog(p));
      }
      const prog = { p, uniforms: {}, attribs: {}, gl };
      const nu = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS);
      for (let i = 0; i < nu; i++) {
        const info = gl.getActiveUniform(p, i);
        const base = info.name.replace(/\[0\]$/, '');
        prog.uniforms[base] = gl.getUniformLocation(p, info.name);
      }
      const na = gl.getProgramParameter(p, gl.ACTIVE_ATTRIBUTES);
      for (let i = 0; i < na; i++) {
        const info = gl.getActiveAttrib(p, i);
        prog.attribs[info.name] = gl.getAttribLocation(p, info.name);
      }
      this.programs[name] = prog;
      return prog;
    }

    /* uniform helpers. GL semantics: uniform* calls act on the CURRENTLY
     * BOUND program — passing another program's location without binding it
     * first is an INVALID_OPERATION no-op. Every setter therefore binds its
     * program first (this was the phantom-yellow-outline bug: the seloutline
     * uSel sampler never left unit 0 and the stroke read the scene itself).
     * Matrices upload transposed: the payload data is row-major. */
    setM4(prog, name, m) { this.gl.useProgram(prog.p); this.gl.uniformMatrix4fv(prog.uniforms[name], true, m); }
    set3(prog, name, v) { this.gl.useProgram(prog.p); this.gl.uniform3f(prog.uniforms[name], v[0], v[1], v[2]); }
    set4(prog, name, v) { this.gl.useProgram(prog.p); this.gl.uniform4f(prog.uniforms[name], v[0], v[1], v[2], v[3]); }
    set2(prog, name, v) { this.gl.useProgram(prog.p); this.gl.uniform2f(prog.uniforms[name], v[0], v[1]); }
    set1f(prog, name, v) { this.gl.useProgram(prog.p); this.gl.uniform1f(prog.uniforms[name], v); }
    set1i(prog, name, v) { this.gl.useProgram(prog.p); this.gl.uniform1i(prog.uniforms[name], v); }

    /* ------------------------------------------------------------- buffers */
    buffer(data, target) {
      const gl = this.gl;
      const b = gl.createBuffer();
      gl.bindBuffer(target || gl.ARRAY_BUFFER, b);
      gl.bufferData(target || gl.ARRAY_BUFFER, data, gl.STATIC_DRAW);
      return b;
    }

    /* vao({in_position: [buf, 3], in_normal: [buf, 3], ...}, indexBuf?, opts?)
     * opts is a per-attribute map: { in_ord: {type: gl.UNSIGNED_INT,
     * divisor: 1} } marks integer attributes (vertexAttribIPointer — a FLOAT
     * pointer would silently feed 0 to the shader) and per-instance rates. */
    vao(prog, attribs, indexBuf, opts) {
      const gl = this.gl;
      const v = gl.createVertexArray();
      gl.bindVertexArray(v);
      for (const [name, [buf, size]] of Object.entries(attribs)) {
        const loc = prog.attribs[name];
        if (loc === undefined || loc < 0) continue;
        const o = (opts || {})[name] || {};
        gl.bindBuffer(gl.ARRAY_BUFFER, buf);
        gl.enableVertexAttribArray(loc);
        if (o.type !== undefined) {
          gl.vertexAttribIPointer(loc, size, o.type, 0, 0);
          if (o.divisor) gl.vertexAttribDivisor(loc, o.divisor);
        } else {
          gl.vertexAttribPointer(loc, size, gl.FLOAT, false, 0, 0);
        }
      }
      if (indexBuf) gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, indexBuf);
      gl.bindVertexArray(null);
      return v;
    }

    /* textured/pos-only quad pipeline: draw arrays/elements with a VAO */
    draw(v, mode, count, indexType, indexBuf) {
      const gl = this.gl;
      gl.bindVertexArray(v);
      if (indexBuf) gl.drawElements(mode, count, indexType || gl.UNSIGNED_INT, 0);
      else gl.drawArrays(mode, 0, count);
      gl.bindVertexArray(null);
    }

    drawRange(v, mode, count, first) {
      const gl = this.gl;
      gl.bindVertexArray(v);
      gl.drawArrays(mode, first, count);
      gl.bindVertexArray(null);
    }

    /* ------------------------------------------------------------ textures */
    textureFromBitmap(bmp, mipmaps) {
      const gl = this.gl;
      const t = gl.createTexture();
      gl.bindTexture(gl.TEXTURE_2D, t);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, bmp);
      if (mipmaps !== false) {
        gl.generateMipmap(gl.TEXTURE_2D);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
      } else {
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
      }
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
      // app default: REPEAT wrap on GLB textures (uv overshoot), CLAMP on the
      // selection mask (see viewport_postfx — phantom-edge stroke quirk).
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.REPEAT);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.REPEAT);
      return t;
    }

    /* ------------------------------------------- splat data textures */
    /* RGBA32F / RGBA16F from packed bin arrays (Float32Array or Uint16Array of
     * half bits). Data textures: NEAREST + CLAMP, so no filtering extensions
     * are needed (the shaders texelFetch; they never sample). */
    floatTex(data, w, h, internal, type) {
      const gl = this.gl;
      const t = gl.createTexture();
      gl.bindTexture(gl.TEXTURE_2D, t);
      gl.texImage2D(gl.TEXTURE_2D, 0, internal, w, h, 0, gl.RGBA, type, data);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
      gl.bindTexture(gl.TEXTURE_2D, null);
      return t;
    }

    /* pad a packed texel stream to w*h*4 components (tile rows round up, the
     * filler texels are never fetched — mirrors SplatGpu._tex) */
    static padTexels(view, comps, halfBytes) {
      if (view.length === comps) return view;
      const Ctor = halfBytes ? Uint16Array : Float32Array;
      const out = new Ctor(comps);
      out.set(view);
      return out;
    }

    dynamicBuffer(data) {
      const gl = this.gl;
      const b = gl.createBuffer();
      gl.bindBuffer(gl.ARRAY_BUFFER, b);
      gl.bufferData(gl.ARRAY_BUFFER, data, gl.DYNAMIC_DRAW);
      return b;
    }

    subData(buf, data) {
      const gl = this.gl;
      gl.bindBuffer(gl.ARRAY_BUFFER, buf);
      gl.bufferSubData(gl.ARRAY_BUFFER, 0, data);
      gl.bindBuffer(gl.ARRAY_BUFFER, null);
    }

    /* instanced strip draw (one quad per splat, order via divisor-1 attr) */
    drawInstanced(v, mode, vertCount, instances) {
      const gl = this.gl;
      gl.bindVertexArray(v);
      gl.drawArraysInstanced(mode, 0, vertCount, instances);
      gl.bindVertexArray(null);
    }

    /* -------------------------------------------------------------- FBOs */
    target(w, h, opts) {
      const gl = this.gl;
      opts = opts || {};
      const tex = gl.createTexture();
      gl.bindTexture(gl.TEXTURE_2D, tex);
      if (opts.channels === 2) {
        gl.texImage2D(gl.TEXTURE_2D, 0, gl.RG8, w, h, 0, gl.RG, gl.UNSIGNED_BYTE, null);
      } else {
        gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, w, h, 0, gl.RGBA, gl.UNSIGNED_BYTE, null);
      }
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S,
                       opts.clamp ? gl.CLAMP_TO_EDGE : gl.REPEAT);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T,
                       opts.clamp ? gl.CLAMP_TO_EDGE : gl.REPEAT);
      const fbo = gl.createFramebuffer();
      gl.bindFramebuffer(gl.FRAMEBUFFER, fbo);
      gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0,
                              gl.TEXTURE_2D, tex, 0);
      let covTex = null;
      if (opts.cov) {
        /* splat coverage channel (viewport_postfx.py attachment 1, the f1
         * trap in Functions §13: R8 UNORM samples as float, R8UI would not) */
        covTex = gl.createTexture();
        gl.bindTexture(gl.TEXTURE_2D, covTex);
        gl.texImage2D(gl.TEXTURE_2D, 0, gl.R8, w, h, 0, gl.RED,
                      gl.UNSIGNED_BYTE, null);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
        gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT1,
                                gl.TEXTURE_2D, covTex, 0);
      }
      let depthTex = null;
      if (opts.depth) {
        depthTex = gl.createTexture();
        gl.bindTexture(gl.TEXTURE_2D, depthTex);
        gl.texImage2D(gl.TEXTURE_2D, 0, gl.DEPTH_COMPONENT24, w, h, 0,
                      gl.DEPTH_COMPONENT, gl.UNSIGNED_INT, null);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
        gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT,
                                gl.TEXTURE_2D, depthTex, 0);
      }
      gl.bindFramebuffer(gl.FRAMEBUFFER, null);
      gl.bindTexture(gl.TEXTURE_2D, null);
      return { fbo, tex, covTex, depthTex, w, h };
    }

    releaseTarget(t) {
      if (!t) return;
      const gl = this.gl;
      gl.deleteTexture(t.tex);
      if (t.covTex) gl.deleteTexture(t.covTex);
      if (t.depthTex) gl.deleteTexture(t.depthTex);
      gl.deleteFramebuffer(t.fbo);
    }
  }

  MM.GL = GL;
})();

/* MindMap viewer — orbit camera + Exponential.InOut tweens.
 * 1:1 ports of src/mindmap/render/camera.py and render/tween.py plus
 * Viewport.tween_camera / fly_to (app/viewport_actions.py). */
(function () {
  'use strict';
  const MM = (window.MM = window.MM || {});
  const clamp = MM.math.clamp;

  class OrbitCamera {
    constructor(style) {
      this.style = style;          // controls + camera sub-dicts
      this.target = [0, 0, 0];
      const p = style.camera.startPosition, t = style.camera.startTarget;
      const dx = p[0] - t[0], dy = p[1] - t[1], dz = p[2] - t[2];
      this.distance = clamp(Math.hypot(dx, dy, dz),
                            style.controls.minDistance, style.controls.maxDistance);
      this.elevation = Math.asin(clamp(dy / this.distance, -1, 1));
      this.azimuth = Math.atan2(dx, -dz);   // 0 => behind camera on -Z, web home
      this.screenSpacePanning = !!style.controls.screenSpacePanning;
    }

    position() {
      const d = this.distance, ce = Math.cos(this.elevation),
            se = Math.sin(this.elevation);
      return [
        this.target[0] + d * ce * Math.sin(this.azimuth),
        this.target[1] + d * se,
        this.target[2] - d * ce * Math.cos(this.azimuth),
      ];
    }

    _clampDist(d) {
      const c = this.style.controls;
      return clamp(d, c.minDistance, c.maxDistance);
    }
    _clampY(y) {
      const c = this.style.controls;
      return Math.max(c.targetYMin, Math.min(c.targetYMax, y));
    }

    /* camera.orbit — right-drag; view_h in CSS px */
    orbit(dx, dy, viewH) {
      this.azimuth -= 2 * Math.PI * dx / viewH;
      this.elevation += 2 * Math.PI * dy / viewH;
      this.elevation = Math.max(0 - MM.math.rad(89), Math.min(MM.math.rad(89),
                                                              this.elevation));
      if (this.elevation < 0) this.elevation = 0;   // polar clamp <= 90 deg
    }

    dolly(factor) { this.distance = this._clampDist(this.distance * factor); }

    /* camera.wheel_dolly(angleDelta.y * -1) */
    wheelDolly(delta) { this.dolly(1.0 + delta * this.style.controls.dollyPerDelta); }

    /* camera.pan — left-drag */
    pan(dx, dy, viewH) {
      const k = this.distance / Math.max(viewH, 1) * this.style.controls.panScale;
      const ca = Math.cos(this.azimuth), sa = Math.sin(this.azimuth);
      const right = [ca, 0, sa];
      let glide;
      if (this.screenSpacePanning) {
        const se = Math.sin(this.elevation), ce = Math.cos(this.elevation);
        glide = [-sa * se, ce, ca * se];
      } else {
        glide = [sa, 0, -ca];
      }
      this.target[0] += (-dx * right[0] + dy * glide[0]) * k;
      this.target[1] = this._clampY(this.target[1] + dy * glide[1] * k);
      this.target[2] += (-dx * right[2] + dy * glide[2]) * k;
    }

    /* camera.pan_vertical — middle-drag (D25 app extension) */
    panVertical(dy, viewH) {
      const k = this.distance / Math.max(viewH, 1) * this.style.controls.panScale;
      this.target[1] = this._clampY(this.target[1] + dy * k);
    }

    /* camera.set_state — scene load restores position + orbit target */
    setState(position, target) {
      this.target = [target[0], target[1], target[2]];
      const dx = position[0] - target[0], dy = position[1] - target[1],
            dz = position[2] - target[2];
      this.distance = this._clampDist(Math.hypot(dx, dy, dz));
      this.elevation = Math.asin(clamp(dy / Math.max(this.distance, 1e-6), -1, 1));
      this.azimuth = Math.atan2(dx, -dz);
    }
  }

  /* tween.exponential_in_out */
  function exponentialInOut(t) {
    if (t <= 0) return 0;
    if (t >= 1) return 1;
    return t < 0.5 ? 0.5 * Math.pow(2, 20 * t - 10)
                   : 1 - 0.5 * Math.pow(2, -20 * t + 10);
  }

  /* TweenSystem, single "camera" slot (the app replaces same-key tweens). */
  class TweenSystem {
    constructor() { this.camera = null; }
    add(t) { this.camera = t; }
    tick(dtMs) {
      const t = this.camera;
      if (!t) return false;
      t.elapsed = Math.min(t.elapsed + dtMs, t.duration);
      const k = exponentialInOut(t.duration > 0 ? t.elapsed / t.duration : 1);
      const cur = t.from.map((a, i) => a + (t.to[i] - a) * k);
      t.apply(cur);
      if (t.elapsed >= t.duration) { this.camera = null; return true; }
      return true;      // still animating
    }
    get active() { return !!this.camera; }
  }

  /* viewport_actions.tween_camera(position+target path) */
  function tweenCamera(cam, tweens, position, target, durationMs) {
    const from = [cam.azimuth, cam.elevation, cam.distance,
                  cam.target[0], cam.target[1], cam.target[2]];
    const dx = position[0] - target[0], dy = position[1] - target[1],
          dz = position[2] - target[2];
    const d = Math.hypot(dx, dy, dz);
    const to = [Math.atan2(dx, -dz), Math.asin(clamp(dy / d, -1, 1)), d,
                target[0], target[1], target[2]];
    tweens.add({ from, to, duration: durationMs, elapsed: 0,
                 apply(v) {
                   cam.azimuth = v[0]; cam.elevation = v[1]; cam.distance = v[2];
                   cam.target[0] = v[3]; cam.target[1] = v[4]; cam.target[2] = v[5];
                 } });
  }

  /* viewport_actions.fly_to — settle at center + TWEEN.settle_offset */
  function flyTo(cam, tweens, style, center, durationMs) {
    const so = style.tween.settleOffset;
    tweenCamera(cam, tweens,
                [center[0] + so[0], center[1] + so[1], center[2] + so[2]],
                center, durationMs);
  }

  MM.camera = { OrbitCamera, TweenSystem, flyTo, tweenCamera, exponentialInOut };
  MM.math.rad = (deg) => deg * Math.PI / 180;
})();

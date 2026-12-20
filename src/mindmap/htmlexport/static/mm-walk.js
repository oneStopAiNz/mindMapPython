/* MindMap viewer — first-person WALK mode ('/' toggles) + the splat-pivot
 * gesture, a 1:1 port of app/walk.py: the orbit rig is driven from a free eye
 * position + yaw/pitch, so every pass (paint, pick, splats) keeps reading the
 * same OrbitCamera state. Motion is damped exactly like the app: the mouse
 * only moves the yaw/pitch TARGET and step() eases toward it while the walk
 * velocity glides exponentially (taps never jerk, releases coast).
 *
 * Controls here: W/A/S/D walk, Q/E rise/sink, Shift sprint (x3), right-drag
 * look (pointer-lock when granted), wheel or +/- tune the speed, Ctrl+click
 * pick a splat pivot, Ctrl+double-click walk to it (rise/sink-and-square-up
 * on the face normal when the pivot is clearly off the eye's height),
 * Esc or / exit — the camera is left EXACTLY where it stands. Viewer quirks
 * (Functions §6.13): '/' outside walk + Ctrl+double-click auto-ENTER walk so
 * the gesture is reachable directly, and the insertion helper never floats
 * (the viewer has no editing state). */
(function () {
  'use strict';
  const MM = (window.MM = window.MM || {});

  /* ---- app/walk.py tuning (world units: topics ~100 tall, home d=447) ---- */
  const WALK_PIVOT = 4.0;            /* orbit pivot kept this far ahead */
  const LOOK_SENS = 0.0042;          /* rad per pixel of mouse movement */
  const PITCH_LIMIT = 89.0 * Math.PI / 180.0;
  const SPEED_DEFAULT = 150.0, SPEED_MIN = 10.0, SPEED_MAX = 1200.0;
  const SPRINT_FACTOR = 3.0;
  const WORLD_LIMIT = 20000.0;       /* far-plane ceiling rail */
  const MOVE_TAU = 0.15, LOOK_TAU = 0.08, GLIDE_MIN = 0.5;
  const WALK_TO_MIN_ARRIVE = 3.0, WALK_TO_COAST = 1.25;
  const WALK_TO_STANDOFF = 12.0, WALK_TO_RISE = 8.0;

  const MOVE_KEYS = { w: 'fwd', s: 'back', a: 'left', d: 'right',
                      q: 'up', e: 'down', shift: 'run' };

  class WalkController {
    constructor(app) {
      this.app = app;
      this.active = false;
      this.speed = SPEED_DEFAULT;
      this.eye = [0, 0, 0];
      this.yaw = 0; this.elev = 0;
      this.yawT = 0; this.elevT = 0;
      this.vel = [0, 0, 0];
      this.keys = {};
      this.pivot = null;             /* ctrl+click splat: exit re-anchors here */
      this.pivotNormal = null;       /* its camera-side facet normal */
      this._wt = null;               /* ctrl+double auto-walk target */
      this._wall = null;             /* square-up stop anchor on the normal */
      this._savedDist = 0;
      this._last = 0;
    }

    toggle() {
      if (this.active) this.exit(); else this.enter();
      return this.active;
    }

    enter() {
      const app = this.app, c = app.camera;
      if (this.active) return;
      this.eye = c.position();
      this.yaw = c.azimuth; this.elev = c.elevation;
      this.yawT = this.yaw; this.elevT = this.elev;   /* start settled */
      this.vel = [0, 0, 0];
      this._savedDist = Math.max(c.distance, WALK_PIVOT);
      app.tweens.camera = null;     /* a fly-to in flight would fight the walker */
      this._writeCamera();
      this.active = true;
      this.keys = {};
      this.pivot = this.pivotNormal = null;
      this._wt = this._wall = null;
      this._last = performance.now() / 1000;
      app.lookLock(true);
      app.status('walk mode ON — WASD move · Q/E rise/sink · Shift sprint · ' +
                 'right-drag look · Ctrl+click picks a splat pivot, ' +
                 'Ctrl+double walks to it · wheel/+/- speed · Esc or / exits');
    }

    /* Leave WITHOUT moving the camera: re-anchor the orbit ON the current
     * gaze ray at the saved distance (position() still evaluates to the
     * eye). A queued ctrl+click pivot anchors on it: no jump, the orbit
     * circles the splat. Mirrors walk.exit(). */
    exit() {
      const app = this.app, c = app.camera;
      if (!this.active) return;
      const piv = this.pivot;
      this.pivot = this.pivotNormal = null;
      if (piv !== null) {
        const dx = this.eye[0] - piv[0], dy = this.eye[1] - piv[1],
              dz = this.eye[2] - piv[2];
        /* Deliberately NOT _clampDist: the 100-unit floor would teleport a
         * nearby walker; the first wheel dolly re-clamps (same quirk). */
        const d = Math.max(Math.hypot(dx, dy, dz), WALK_PIVOT);
        c.azimuth = Math.atan2(dx, -dz);
        c.elevation = Math.asin(Math.max(-1, Math.min(1, dy / d)));
        c.distance = d;
        c.target = [piv[0], piv[1], piv[2]];
        this._disarm();
        app.status('walk mode off — orbit pivots on the splat you picked');
        app._dirty = true;
        return;
      }
      const ce = Math.cos(this.elev);
      const fx = -ce * Math.sin(this.yaw), fy = -Math.sin(this.elev),
            fz = ce * Math.cos(this.yaw);
      const d = Math.max(c._clampDist(this._savedDist), WALK_PIVOT);
      c.azimuth = this.yaw;
      c.elevation = this.elev;      /* preserved (even if negative) — no tilt snap */
      c.distance = d;
      c.target = [this.eye[0] + fx * d, this.eye[1] + fy * d, this.eye[2] + fz * d];
      this._disarm();
      app.status('walk mode off — camera left where you stood');
      app._dirty = true;
    }

    _disarm() {
      this.active = false;
      this.keys = {};
      this.vel = [0, 0, 0];
      this._wt = this._wall = null;
      /* a pending splat pivot belongs to THIS walking session only */
      this.pivot = this.pivotNormal = null;
      this.app.lookLock(false);
    }

    /* target = eye + gaze·WALK_PIVOT, so position() comes back as the eye.
     * Gaze convention (render/camera.py): f = (−cos e sin a, −sin e, cos e cos a). */
    _writeCamera() {
      const c = this.app.camera;
      c.azimuth = this.yaw; c.elevation = this.elev;
      c.distance = WALK_PIVOT;
      const ce = Math.cos(this.elev);
      c.target = [this.eye[0] - ce * Math.sin(this.yaw) * WALK_PIVOT,
                  this.eye[1] - Math.sin(this.elev) * WALK_PIVOT,
                  this.eye[2] + ce * Math.cos(this.yaw) * WALK_PIVOT];
    }

    keyDown(name) {
      if (name !== 'run') this._wt = this._wall = null;  /* a real key takes over */
      this.keys[name] = true;
    }
    keyUp(name) { delete this.keys[name]; }

    lookPixels(dx, dy) {
      /* mouse right looks right, mouse down looks down (e positive = down) */
      this.yawT += dx * LOOK_SENS;
      this.elevT = Math.max(-PITCH_LIMIT,
                            Math.min(PITCH_LIMIT, this.elevT + dy * LOOK_SENS));
    }

    /* Aim the gaze TARGET at a world point; yaw unwraps onto the nearest
     * branch so turning behind takes the short way (face() port). */
    face(point) {
      const dx = point[0] - this.eye[0], dy = point[1] - this.eye[1],
            dz = point[2] - this.eye[2];
      const L = Math.hypot(dx, dy, dz);
      if (L < 1e-6) return false;
      let a = Math.hypot(dx, dz) > 1e-9 ? Math.atan2(-dx, dz) : this.yawT;
      a = this.yawT + (((a - this.yawT + Math.PI) % (2 * Math.PI) +
                        2 * Math.PI) % (2 * Math.PI)) - Math.PI;
      this.yawT = a;
      this.elevT = Math.max(-PITCH_LIMIT, Math.min(PITCH_LIMIT,
        Math.asin(Math.max(-1, Math.min(1, -dy / L)))));
      if (this.active) this.app._dirty = true;
      return true;
    }

    /* Ctrl+double-click auto-walk: stride to `point`; with the pivot's
     * horizontal surface normal, square up instead — the stop anchor floats
     * WALK_TO_STANDOFF off the face ON that normal at the PIVOT's height, so
     * a wall point above/below the eye is met eye-to-eye, looking straight
     * into it (walk_to port). */
    walkToPoint(point, normal) {
      this._wt = [point[0], point[1], point[2]];
      this._wall = normal ? [this._wt[0] + normal[0] * WALK_TO_STANDOFF,
                             this._wt[1],
                             this._wt[2] + normal[2] * WALK_TO_STANDOFF] : null;
      this.face(point);
      this.app._dirty = true;
    }

    speedStep(delta) {
      const f = delta > 0 ? 1.15 : (delta < 0 ? 1 / 1.15 : 1.0);
      this.speed = Math.max(SPEED_MIN, Math.min(SPEED_MAX, this.speed * f));
      this.app.status('walk speed ' + Math.round(this.speed) + ' u/s');
    }

    /* 16 ms tick (dt seconds, clamped by the caller): ease look, glide the
     * velocity, integrate. step() port with both auto-walk modes. */
    step(dt) {
      if (!this.active) return;
      const app = this.app, c = app.camera;
      const now = performance.now() / 1000;
      if (dt === undefined || dt === null) {
        dt = Math.min(Math.max(now - this._last, 0.0), 0.05);
      }
      this._last = now;
      /* scene loads / fly tweens write the rig behind our back */
      const p = c.position();
      if (Math.abs(c.distance - WALK_PIVOT) > 1e-6 ||
          Math.hypot(p[0] - this.eye[0], p[1] - this.eye[1],
                     p[2] - this.eye[2]) > 1e-4) {
        this._disarm();
        app.status('walk mode off (camera moved externally)');
        return;
      }
      if (dt <= 0) return;
      let moved = false;

      const k = 1.0 - Math.exp(-dt / LOOK_TAU);
      const look = [['yaw', this.yawT], ['elev', this.elevT]];
      for (const [attr, t] of look) {
        const gap = t - this[attr];
        if (Math.abs(gap) < 1e-5) continue;
        this[attr] = this[attr] + gap * k;
        moved = true;
      }

      let keys = this.keys;
      const wt = this._wt, wall = this._wall;
      let dx = 0, dz = 0, dy = 0;
      if (wt !== null && wall === null) {
        /* classic auto-walk: faked fwd, released inside the brake run-off */
        this.face(wt);
        const gd = Math.hypot(wt[0] - this.eye[0], wt[2] - this.eye[2]);
        const hv = Math.hypot(this.vel[0], this.vel[2]);
        if (gd <= WALK_TO_MIN_ARRIVE + hv * MOVE_TAU * WALK_TO_COAST) {
          this._wt = null;
          app.status('walk: arrived at the splat pivot');
        } else {
          keys = Object.assign({}, keys, { fwd: true });
        }
      }
      const v = this.speed * (keys.run ? SPRINT_FACTOR : 1.0);
      const sa = Math.sin(this.yaw), ca = Math.cos(this.yaw);
      if (keys.fwd) { dx = -sa; dz = ca; }
      else if (keys.back) { dx = sa; dz = -ca; }
      if (keys.right) { dx -= ca; dz -= sa; }
      else if (keys.left) { dx += ca; dz += sa; }
      const hl0 = Math.hypot(dx, dz);
      if (hl0 > 1e-9) { dx = dx / hl0 * v; dz = dz / hl0 * v; }
      dy = (keys.up ? v : 0) + (keys.down ? -v : 0);
      if (wt !== null && wall !== null) {
        /* rise/sink-and-square-up: gaze rides the pivot while the eye glides
         * to the standoff anchor; each axis releases inside its brake window;
         * at rest the gaze settles LEVEL onto the face. */
        this.face(wt);
        const cb = MOVE_TAU * WALK_TO_COAST;
        const xb = WALK_TO_MIN_ARRIVE + cb * Math.hypot(this.vel[0], this.vel[2]);
        const yb = WALK_TO_MIN_ARRIVE + cb * Math.abs(this.vel[1]);
        const gx = wall[0] - this.eye[0], gz = wall[2] - this.eye[2];
        const gy = wall[1] - this.eye[1], hlg = Math.hypot(gx, gz);
        if (hlg <= xb && Math.abs(gy) <= yb) {
          this._wt = this._wall = null;
          this.face([wt[0], this.eye[1], wt[2]]);    /* level onto the face */
          app.status('walk: arrived at the splat pivot');
          dx = 0; dy = 0; dz = 0;
        } else {
          dx = hlg > xb ? v * gx / hlg : 0;
          dz = hlg > xb ? v * gz / hlg : 0;
          dy = gy > yb ? v : (gy < -yb ? -v : 0);
        }
      }

      const kv = 1.0 - Math.exp(-dt / MOVE_TAU);
      const resting = dx === 0 && dy === 0 && dz === 0;
      const want = [dx, dy, dz];
      for (let i = 0; i < 3; i++) {
        let nv = this.vel[i] + (want[i] - this.vel[i]) * kv;
        if (resting && Math.abs(nv) < GLIDE_MIN) nv = 0;   /* settle coasting axes */
        if (nv !== this.vel[i]) moved = true;
        this.vel[i] = nv;
      }
      if (this.vel[0] || this.vel[1] || this.vel[2]) {
        for (let i = 0; i < 3; i++) {
          this.eye[i] = Math.max(-WORLD_LIMIT, Math.min(
            WORLD_LIMIT, this.eye[i] + this.vel[i] * dt));
        }
        moved = true;
      }
      if (moved) { this._writeCamera(); app._dirty = true; }
    }
  }

  MM.walk = { WalkController, MOVE_KEYS, WALK_PIVOT, WALK_TO_RISE,
              WALK_TO_STANDOFF, SPEED_DEFAULT };
})();

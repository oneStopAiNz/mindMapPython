"""Viewport snapshot: PNG + embedded render camera (the video-diffusion loop).

F9 (or File ▸ Save Viewport Snapshot…) briefly enters the F12 fullscreen
viewport, grabs the next painted frame at monitor resolution and writes it as
a PNG whose pixels an image/video diffusion model can consume directly, while
a ``tEXt`` chunk (keyword ``MindMapCamera``) carries a JSON snapshot of the
full render camera + view state. The chunk is invisible to image tools; this
app reads it back.

File ▸ "Load Snapshot + Play Video…" treats the PNG as a SELECTOR only: the
exact camera pose, clip planes and view flags are restored from that chunk,
and its pixels are never rendered. The in-viewport overlay
(app/video_overlay.py) waits for the VIDEO's own frame 0 to decode, fades the
live viewport into it over ``fade_seconds`` seconds (default 3 s — set at
capture time and persisted IN the PNG, so the replay honours whatever value
was embedded), then rolls the clip (``snapshot.mp4`` next to the png, else a
file dialog).

Env knob: ``MINDMAP_SNAPSHOT_FADE=<seconds>`` changes the default embedded at
capture; a loaded PNG's own metadata always wins at playback.

Snapshots ▸ Edit… (app/snapshot_edit.py) changes the embedded fade AFTER the
fact: ``embed_fades()`` rewrites the PNG's ``fade_seconds``/``fade_out_seconds``
in place, and the dialog can also remember the pair as the default embedded by
future F9 captures.
"""

from __future__ import annotations

import json
import math
import os
import time
from pathlib import Path

META_KEYWORD = "MindMapCamera"        # PNG tEXt keyword (ASCII, <=79 chars)
META_SCHEMA_V = 1
DEFAULT_FADE_SECONDS = 3.0
VIDEO_SUFFIXES = (".mp4", ".mov", ".mkv", ".webm", ".m4v", ".avi")

# the capture dialog's suggested name; collisions grow a counter suffix
SNAPSHOT_NAME = "snapshot.png"


def default_fade_seconds() -> float:
    """Fade duration embedded at capture: MINDMAP_SNAPSHOT_FADE, else 3.0."""
    raw = os.environ.get("MINDMAP_SNAPSHOT_FADE", "")
    try:
        v = float(raw)
    except ValueError:
        return DEFAULT_FADE_SECONDS
    return max(0.05, min(120.0, v))


# ---------------------------------------------------------------- metadata json
def build_meta(camera, *, scene="", video="", fade_seconds=None,
               fade_out_seconds=None, fog=True, shadow=True) -> dict:
    """Qt-free camera snapshot of the render state (position/target mirror
    scene.json's save_state() so both restore through camera.set_state())."""
    pos = list(map(float, camera.position()))
    tgt = list(map(float, camera.target))
    from mindmap.spec_constants import CAMERA
    if fade_seconds is None:
        fade_seconds = default_fade_seconds()
    if fade_out_seconds is None:
        fade_out_seconds = fade_seconds
    return {
        "v": META_SCHEMA_V,
        "position": pos, "target": tgt,
        "distance": float(camera.distance),
        "elevation_deg": math.degrees(float(camera.elevation)),
        "azimuth_deg": math.degrees(float(camera.azimuth)),
        "fov": float(getattr(camera, "fov", CAMERA.fov)), "near": float(camera.near),
        "far": float(camera.far),
        "free_zoom": bool(camera.free_zoom),
        "screen_space_panning": bool(camera.screen_space_panning),
        "fog": bool(fog), "shadow": bool(shadow),
        # pixel geometry is injected by the grab block at save time
        "width": 0, "height": 0, "device_pixel_ratio": 1.0,
        "scene": str(scene or ""), "video": str(video or ""),
        "fade_seconds": float(fade_seconds),
        # exit dissolve (Snapshots ▸ Edit, 2026-12-24): mirrors the entry fade
        # unless set apart; an explicit 0 fades back as fast as the pump runs
        "fade_out_seconds": float(fade_out_seconds),
        "saved": time.strftime("%Y-%m-%dT%H:%M:%S"),
    }


def save_rgba_png(path, rgba_top_down: bytes, w: int, h: int, meta: dict) -> bool:
    """Write an RGBA8 PNG with the MindMapCamera JSON in a tEXt chunk."""
    from PIL import Image, PngImagePlugin
    img = Image.frombytes("RGBA", (w, h), bytes(rgba_top_down))
    pi = PngImagePlugin.PngInfo()
    pi.add_text(META_KEYWORD, json.dumps(meta, separators=(",", ":"),
                                         ensure_ascii=True))
    img.save(str(path), "PNG", pnginfo=pi)
    return True


def load_meta(path) -> dict | None:
    """The embedded camera dict, or None when the PNG carries none/bogus."""
    from PIL import Image
    with Image.open(str(path)) as img:
        raw = (img.text or {}).get(META_KEYWORD)
    if not raw:
        return None
    try:
        meta = json.loads(raw)
    except (ValueError, TypeError):
        return None
    return meta if isinstance(meta, dict) and "position" in meta else None


def load_rgba(path) -> tuple[int, int, bytes]:
    """PNG pixels as (w, h, top-down RGBA8 bytes) for the overlay still."""
    from PIL import Image
    img = Image.open(str(path)).convert("RGBA")
    return img.width, img.height, img.tobytes()


def embed_fades(path, fade_in: float, fade_out: float) -> dict | None:
    """Rewrite the MindMapCamera fade fields IN PLACE in an existing snapshot
    PNG (Snapshots ▸ Edit, 2026-12-24). Pixels are re-encoded as RGBA8 (the
    same layout F9 writes), every other metadata key is preserved; returns the
    updated dict, or None when the PNG carries no snapshot metadata. A fade_in
    below the 0.05 replay floor is clamped up; fade_out may be 0 (instant
    exit dissolve)."""
    try:
        meta = load_meta(path)
    except OSError:                     # missing file / not a PNG at all
        return None
    if meta is None:
        return None
    fade_in = max(0.05, min(120.0, float(fade_in)))
    fade_out = max(0.0, min(120.0, float(fade_out)))
    w, h, rgba = load_rgba(path)
    meta["fade_seconds"] = fade_in
    meta["fade_out_seconds"] = fade_out
    save_rgba_png(path, rgba, w, h, meta)
    return meta


def apply_meta(viewport, meta: dict, animate: bool = False) -> list[str]:
    """Restore the render state build_meta() captured; returns human warnings.
    animate=False snaps the pose via set_state(); animate=True restores
    everything EXCEPT the pose — the caller glides there with
    OverlayMixin.walk_to_pose (the "walk to the stored camera position")."""
    warns: list[str] = []
    if int(meta.get("v", 0)) != META_SCHEMA_V:
        warns.append(f"snapshot metadata schema v{meta.get('v')} — "
                     f"this build understands v{META_SCHEMA_V}")
    c = viewport.camera
    # BAND SELECTION (never yank): the free_zoom toggle must not re-clamp the
    # live distance while we are about to restore an exact pose. A snapshot
    # captured inside a splat (distance < spec 100) is only reachable and
    # stable with the free band on, so widen it whenever the stored distance
    # is out of the spec 100..800 range, whatever the flag said.
    from mindmap.spec_constants import CONTROLS
    stored_d = float(meta.get("distance") or 0.0)
    band_free = bool(meta.get("free_zoom", False))
    if stored_d and not (CONTROLS.min_distance <= stored_d <= CONTROLS.max_distance):
        band_free = True
    if "free_zoom" in meta or band_free:
        c.free_zoom = band_free            # direct: no set_free_zoom() clamp
    near, far = meta.get("near"), meta.get("far")
    if near is not None and far is not None:
        c.set_clipping(float(near), float(far))
    if "fov" in meta and hasattr(c, "set_fov"):
        c.set_fov(float(meta["fov"]))       # focal length rode the capture too
    if "screen_space_panning" in meta:
        c.screen_space_panning = bool(meta["screen_space_panning"])
    if "fog" in meta and hasattr(viewport, "set_fog"):
        viewport.set_fog(bool(meta["fog"]))
    if "shadow" in meta and hasattr(viewport, "set_sao"):
        viewport.set_sao(bool(meta["shadow"]))
    if not animate:
        c.set_state(meta["position"], meta.get("target") or [0.0, 0.0, 0.0])
    viewport.update()
    return warns


# ------------------------------------------------------------------ file names
def unique_dest(directory, name: str = SNAPSHOT_NAME) -> str:
    """snapshot.png, snapshot-2.png, ... — never silently overwrite."""
    d = Path(directory)
    stem, suffix = Path(name).stem, Path(name).suffix
    for i in range(1, 1000):
        cand = d / (SNAPSHOT_NAME if i == 1 else f"{stem}-{i}{suffix}")
        if not cand.exists():
            return str(cand)
    return str(d / f"{stem}-{int(time.time())}{suffix}")


def find_sibling_video(png_path):
    """The diffusion output is usually saved beside the still with the same
    basename (snapshot.png -> snapshot.mp4). None when absent."""
    stem = Path(png_path).with_suffix("")
    for suf in VIDEO_SUFFIXES:
        cand = stem.with_suffix(suf)
        if cand.exists():
            return str(cand)
    return None


# ---------------------------------------------------------------------- window
class SnapshotMixin:
    """Mixed into MainWindow (app/window.py). Uses self._fullscreen /
    _fs_enter / _fs_leave / fullscreen_geometry from FullscreenMixin, plus
    self.viewport and self.set_status. State: self._snap (in-flight capture)."""

    def act_snapshot(self, _checked: bool = False, fade_seconds: float | None = None):
        """F9 / File menu: F12 fullscreen -> grab the next painted frame at
        monitor resolution -> save snapshot.png with the camera metadata ->
        restore the window state that was visible before. `_checked` absorbs
        the QAction.triggered bool — without it the menu click would land in
        fade_seconds as False (crash guard, 2026-12-22)."""
        if getattr(self, "_snap", None) is not None:
            self.set_status("snapshot already in flight — wait for the grab")
            return
        if getattr(self, "_snap_job", None) is not None:
            self.set_status("snapshot replay is arming — wait")
            return
        if self.viewport.overlay_active():
            self.set_status("snapshot: close the playing overlay first (Esc)")
            return
        vp = self.viewport
        last_dir = getattr(self, "_snap_dir", None) or getattr(vp, "scene_dir", "") \
            or (str(Path(self.scene_path).parent) if getattr(self, "scene_path", "")
                else str(Path.cwd()))
        from PySide6.QtWidgets import QFileDialog
        dest, _ = QFileDialog.getSaveFileName(
            self, "Save viewport snapshot", unique_dest(last_dir),
            "PNG image (*.png)")
        if not dest:
            return
        # Snapshots ▸ Edit can remember (fade_in, fade_out) as the capture
        # default (window._snap_fade); an explicit fade_seconds arg wins.
        remembered = getattr(self, "_snap_fade", None)
        if fade_seconds is not None:
            fade, fade_out = float(fade_seconds), None
        elif remembered is not None:
            fade, fade_out = float(remembered[0]), float(remembered[1])
        else:
            fade, fade_out = default_fade_seconds(), None
        self._snap = {"dest": dest, "was_fs": self._fullscreen, "fade": fade,
                      "fade_out": fade_out}
        if not self._fullscreen:
            self._fs_enter()
        self.set_status(f"snapshot: capturing at {fade:g}s embedded fade…")
        from PySide6.QtCore import QTimer
        QTimer.singleShot(80, lambda: self._snap_settle(30))

    def _snap_settle(self, tries: int):
        """Wait (max ~1.5 s) until the widget really covers the fullscreen
        rect, then arm the metadata-carrying grab on the next painted frame."""
        snap = getattr(self, "_snap", None)
        if snap is None:
            return
        vp = self.viewport
        rect = self.fullscreen_geometry()
        if rect is not None and tries > 0:
            dpr = vp.devicePixelRatio()
            if (abs(vp.width() * dpr - rect.width()) > 8
                    or abs(vp.height() * dpr - rect.height()) > 8):
                from PySide6.QtCore import QTimer
                QTimer.singleShot(50, lambda: self._snap_settle(tries - 1))
                return
        meta = build_meta(vp.camera, scene=getattr(self, "scene_path", "") or "",
                          video=getattr(vp, "source_video", "") or "",
                          fade_seconds=snap["fade"],
                          fade_out_seconds=snap.get("fade_out"),
                          fog=getattr(vp, "fog_enabled", True),
                          shadow=getattr(vp, "sao_enabled", True))
        vp.grab_next(snap["dest"], self._snap_done, meta=meta)

    def _snap_done(self, path: str, ok: bool):
        snap = getattr(self, "_snap", None)
        self._snap = None
        if snap is not None and not snap["was_fs"]:
            self._fs_leave()            # restores chrome + window placement
        if ok:
            self._snap_dir = str(Path(path).parent)
            fade = snap["fade"] if snap else 0.0
            fo = (snap or {}).get("fade_out")
            fo = fade if fo is None else fo
            self.set_status(f"snapshot saved -> {path} (camera embedded, "
                            f"fade {fade:g}s in / {fo:g}s out)")
        else:
            self.set_status(f"snapshot FAILED writing {path}")

    def act_load_snapshot(self, _checked: bool = False, path: str | None = None):
        """File menu: read a snapshot PNG (metadata only — its pixels are
        never rendered), WALK the camera to the stored pose inside the same
        F12 fullscreen the capture used (so the live framing matches the
        saved view), fade viewport -> the video's frame 0 over fade_seconds,
        play the clip once, then fade back to the live scene — leaving the
        fullscreen the replay ran in (changed 2026-12-23: it used to restore
        the window state). `_checked` swallows the QAction.triggered bool.
        Bound to F8 (app/keymap.py)."""
        if not isinstance(path, str):
            from PySide6.QtWidgets import QFileDialog
            last = getattr(self, "_snap_dir", None) or str(Path.cwd())
            path, _ = QFileDialog.getOpenFileName(self, "Load snapshot", last,
                                                  "Snapshot PNG (*.png)")
            if not path:
                return
        meta = load_meta(path)
        if meta is None:
            self.set_status(f"{Path(path).name}: no {META_KEYWORD} metadata "
                            "— this PNG was not saved by F9")
            return
        vp = self.viewport
        warns = apply_meta(vp, meta, animate=True)
        self._snap_dir = str(Path(path).parent)
        video = find_sibling_video(path)
        fade = float(meta.get("fade_seconds", DEFAULT_FADE_SECONDS))
        fo_raw = meta.get("fade_out_seconds")
        fade_out = fade if fo_raw is None else float(fo_raw)
        if video is None:
            from PySide6.QtWidgets import QFileDialog
            video, _ = QFileDialog.getOpenFileName(
                self, "Pick the video generated from this snapshot",
                str(Path(path).parent), "Video (*.mp4 *.mov *.mkv *.webm "
                "*.m4v *.avi)")
        extra = (" · " + "; ".join(warns)) if warns else ""
        if not video:
            # PNG pixels are deliberately not displayed: metadata was the
            # point of the file; without a clip there is nothing to play.
            if not vp.walk_to_pose(meta):
                apply_meta(vp, meta)        # no tween rig: snap as fallback
            self.set_status("snapshot loaded — camera walking to the captured "
                            "pose; no video picked" + extra)
            return
        # Replay needs the CAPTURE geometry: windowed vs fullscreen framing
        # differ (projection aspect), which is why a plain restore "did not
        # snap back to the same viewport". Enter F12 just like capture does.
        self._snap_job = {"meta": meta, "video": video, "fade": fade}
        self._snap_fs = not self._fullscreen
        if self._snap_fs:
            self._fs_enter()
            from PySide6.QtCore import QTimer
            QTimer.singleShot(80, lambda: self._snap_replay_settle(30))
        else:
            self._snap_replay_settle(0)
        self.set_status(f"snapshot loaded — walking to the pose; fading into "
                        f"{Path(video).name}'s frame 0 over {fade:g}s in / "
                        f"{fade_out:g}s out" + extra)

    def _snap_replay_settle(self, tries: int):
        """Wait until the viewport really covers the fullscreen rect (same
        settle rule as capture), then arm the overlay: camera walk + frame-0
        decode run concurrently; the fade opens when both land."""
        job = getattr(self, "_snap_job", None)
        if job is None:
            return
        vp = self.viewport
        rect = self.fullscreen_geometry()
        if rect is not None and tries > 0:
            dpr = vp.devicePixelRatio()
            if (abs(vp.width() * dpr - rect.width()) > 8
                    or abs(vp.height() * dpr - rect.height()) > 8):
                from PySide6.QtCore import QTimer
                QTimer.singleShot(50, lambda: self._snap_replay_settle(tries - 1))
                return
        self._snap_job = None
        vp.on_overlay_closed = self._snap_replay_closed
        try:
            started = vp.start_snapshot_overlay(job["meta"], job["video"],
                                                fade_seconds=job["fade"])
        except Exception as ex:      # never strand the replay in fullscreen
            started = False
            self.set_status(f"snapshot replay error: {ex}")
        if not started:
            self.set_status(f"snapshot replay failed: {job['video']}")
            self._snap_replay_closed()

    def _snap_replay_closed(self, reason: str = "finished"):
        """on_overlay_closed hook: the replay STAYS in the F12 fullscreen it
        ended in (2026-12-23: no auto-leave — F12/Esc exit manually, and a
        follow-up replay reuses the same geometry). The hook stays as the
        window-side landing point for close bookkeeping; the game trigger
        engine listens to the viewport's on_overlay_event directly."""
        self._snap_fs = False

    # ---------------------------------------------------- Snapshots ▸ Edit…
    def act_snapshot_edit(self, _checked: bool = False, path: str | None = None):
        """Snapshots ▸ Edit… menu action: pick a snapshot PNG and change the
        fade-in / fade-out of its video overlay via a popup
        (app/snapshot_edit.py). `_checked` absorbs the QAction.triggered bool
        (crash guard, same as act_snapshot)."""
        if not isinstance(path, str):
            from PySide6.QtWidgets import QFileDialog
            last = getattr(self, "_snap_dir", None) or str(Path.cwd())
            path, _ = QFileDialog.getOpenFileName(
                self, "Edit snapshot fades", last, "Snapshot PNG (*.png)")
            if not path:
                return
        meta = load_meta(path)
        if meta is None:
            self.set_status(f"{Path(path).name}: no {META_KEYWORD} metadata — "
                            "this PNG was not saved by F9")
            return
        from mindmap.app.snapshot_edit import SnapshotFadeDialog
        dlg = SnapshotFadeDialog(path, meta, self)
        if not dlg.exec():
            return
        fade_in, fade_out, remember = dlg.values()
        self.apply_snapshot_fades(path, fade_in, fade_out, remember)

    def apply_snapshot_fades(self, path, fade_in: float, fade_out: float,
                             remember: bool = False) -> bool:
        """Dialog-free half of Snapshots ▸ Edit: rewrite the PNG's fade
        metadata (embed_fades) and optionally store the pair on the window as
        the future F9 capture default. True = the file was updated."""
        meta = embed_fades(path, fade_in, fade_out)
        if meta is None:
            self.set_status(f"{Path(path).name}: no {META_KEYWORD} metadata — "
                            "nothing was changed")
            return False
        self._snap_dir = str(Path(path).parent)
        note = ""
        if remember:
            self._snap_fade = (float(fade_in), float(fade_out))
            note = " — remembered for future F9 captures"
        self.set_status(f"{Path(path).name}: fades {float(fade_in):g}s in / "
                        f"{float(fade_out):g}s out (embedded){note}")
        return True


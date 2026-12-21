"""Video → Mind Map feature glue for MainWindow (2026-12-14).

Entry points (all lead to act_import_video):

  * File ▸ "Import Video → Mind Map…" (Ctrl+Shift+V)
  * dragging a .mp4/.mkv/.mov/.webm/… onto the window
  * headless env hook MINDMAP_VIDEO_IMPORT=<video>[;<out.json>] at boot

Flow: a settings dialog (models + output folder + re-extract toggle) → a
QThread runs mindmap.ai.pipeline.run (subtitles — or ffmpeg → whisper — →
distill → scene) → progress signals drive the existing floating
ProgressOverlay → on success the generated scene is opened through the normal
staged open_scene() path, so it behaves exactly like Load.

Nothing about the heavy lifting lives here: this module is only Qt orchestration
(all logic is in the Qt-free mindmap/ai/*, keeping it unit-testable headless).
The worker never touches the viewport — every GL-touching step (open_scene) runs
on the GUI thread after the thread joins.
"""

from __future__ import annotations

import os
from pathlib import Path

from PySide6.QtCore import QObject, QThread, Signal
from PySide6.QtWidgets import (
    QCheckBox, QComboBox, QDialog, QDialogButtonBox, QFileDialog, QFormLayout,
    QLabel, QLineEdit, QMessageBox,
)

from mindmap.ai import audio as ai_audio
from mindmap.ai import pipeline as ai_pipeline
from mindmap.ai import subtitles as ai_subtitles
from mindmap.ai.ollama import OllamaError

VIDEO_NAME_FILTER = "Video / audio (" + " ".join("*" + e for e in ai_audio.MEDIA_EXTS) + ")"


def is_video_path(path) -> bool:
    return str(path).lower().endswith(ai_audio.MEDIA_EXTS)


def analysis_dir(video: Path) -> Path:
    """Default output home: an ``analysis/`` folder beside the video (the user's
    chosen layout). Overridable per-run in the dialog."""
    return Path(video).parent / "analysis"


# --------------------------------------------------------------------- worker
class _VideoWorker(QObject):
    """Runs pipeline.run off the GUI thread. Emits fraction-boundary progress;
    cancel() flips a flag the pipeline checks between every blocking unit."""
    stage = Signal(float, str, str)
    log = Signal(str)
    done = Signal(dict)
    failed = Signal(str, str)          # (message, hint)

    def __init__(self, kwargs):
        super().__init__()
        self._kwargs = kwargs
        self._cancel = False

    def cancel(self):
        self._cancel = True

    def run(self):
        try:
            res = ai_pipeline.run(
                progress=lambda f, l, d: self.stage.emit(f, l, d),
                log=lambda m: self.log.emit(m),
                cancel=lambda: self._cancel,
                **self._kwargs)
        except ai_pipeline.PipelineCancel:
            self.failed.emit("video import cancelled", "")
            return
        except ai_pipeline.PipelineError as e:
            self.failed.emit(str(e), "")
            return
        except OllamaError as e:
            self.failed.emit(str(e), getattr(e, "hint", ""))
            return
        except ai_audio.AudioError as e:
            self.failed.emit(str(e), getattr(e, "hint", ""))
            return
        except Exception as e:                          # noqa: BLE001
            self.failed.emit(f"video import failed: {e}", "")
            return
        self.done.emit(res)


# --------------------------------------------------------------------- dialog
class VideoImportDialog(QDialog):
    """Engine + model + destination chooser. When a .vtt/.srt beside the video is
    detected (or picked manually) the transcriber fields fold away and the run
    distills straight from the cues. The 'Transcriber' selector otherwise swaps
    between the pluggable ASR backends (mindmap.ai.asr); the chat/distill model
    always comes from the local Ollama server."""

    ENGINES = (
        ("auto (best available)", ""),
        ("faster-whisper — local GPU/CPU (recommended)", "faster-whisper"),
        ("Ollama — whisper model", "ollama"),
        ("OpenAI-compatible server / API (OpenAI, Groq, xOllama…)",
         "openai-compat"),
    )
    FW_MODELS = ("large-v3", "large-v3-turbo", "distil-large-v3", "medium",
                 "small", "base", "tiny")

    def __init__(self, parent, video: str, asr_names=(), chat_names=(),
                 default_out=None, default_assets=None):
        super().__init__(parent)
        self.setWindowTitle("Import video → Mind Map")
        self.video = str(video)
        form = QFormLayout(self)
        src = QLabel(Path(self.video).name)
        src.setToolTip(self.video)
        form.addRow("Source:", src)
        self.out_dir = QLineEdit(str(default_out or analysis_dir(video)))
        self.out_dir.setPlaceholderText("output folder for the scene + transcript")
        form.addRow("Output folder:", self._with_browse(self.out_dir, self._pick_out))
        self.assets_dir = QLineEdit(str(default_assets
                                        or Path(self.out_dir.text()) / "assets"))
        self.assets_dir.setPlaceholderText("folder for placeholder GLBs + prompt files")
        form.addRow("Asset stubs:", self._with_browse(self.assets_dir, self._pick_assets))
        self.out_dir.editingFinished.connect(
            lambda: self.assets_dir.setText(str(Path(self.out_dir.text()) / "assets")))

        # ---- subtitle shortcut: real captions ARE the transcript --------------
        self.use_subs = QCheckBox("skip transcription — load subtitles instead")
        self.sub_path = QLineEdit("")
        self.sub_path.setPlaceholderText(
            "no subtitle file detected — browse for a .vtt/.srt beside the video")
        found = ai_subtitles.find(self.video)
        if found is not None:
            self.sub_path.setText(str(found))
            self.sub_path.setPlaceholderText(str(found))
            self.use_subs.setChecked(True)
        form.addRow("Subtitles:", self.use_subs)
        form.addRow("", self._with_browse(self.sub_path, self._pick_sub))
        self.use_subs.toggled.connect(self._engine_changed)

        # ---- transcriber engine + its per-backend fields ---------------------
        from mindmap.ai.asr import FasterWhisperBackend
        has_fw = FasterWhisperBackend.installed()
        self.engine = QComboBox()
        for label, key in self.ENGINES:
            self.engine.addItem(label, key)
        if not asr_names:                       # no ollama whisper present
            self.engine.setItemText(2, "Ollama — whisper (none detected)")
        if not has_fw:
            self.engine.setItemText(
                1, "faster-whisper — local (not installed: pip install faster-whisper)")
        self.engine.currentIndexChanged.connect(self._engine_changed)
        form.addRow("Transcriber:", self.engine)

        self.fw = QComboBox()
        for m in self.FW_MODELS:
            self.fw.addItem(m, m)
        form.addRow("  faster-whisper model:", self.fw)

        self.asr = QComboBox()
        self.asr.addItem("auto-detect (largest whisper)", "")
        for n in asr_names:
            self.asr.addItem(n, n)
        form.addRow("  Ollama whisper model:", self.asr)

        self.asr_url = QLineEdit(os.environ.get("MINDMAP_ASR_URL", ""))
        self.asr_url.setPlaceholderText("https://api.groq.com/openai  or  http://localhost:8000")
        self.asr_key = QLineEdit(os.environ.get("MINDMAP_ASR_KEY", ""))
        self.asr_key.setEchoMode(QLineEdit.Password)
        self.asr_key.setPlaceholderText("API key (blank for a local server)")
        self.asr_om = QLineEdit(os.environ.get("MINDMAP_ASR_MODEL", "whisper-1"))
        self.asr_om.setPlaceholderText("model name, e.g. whisper-large-v3-turbo")
        form.addRow("  server URL:", self.asr_url)
        form.addRow("  API key:", self.asr_key)
        form.addRow("  model name:", self.asr_om)

        # ---- chat / distill model (always local Ollama) ----------------------
        self.chat = QComboBox()
        self.chat.addItem("auto-detect (best chat)", "")
        for n in chat_names:
            self.chat.addItem(n, n)
        form.addRow("Distill model:", self.chat)
        self.refresh = QCheckBox("re-extract audio + re-transcribe (ignore cache)")
        form.addRow("", self.refresh)
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.button(QDialogButtonBox.Ok).setText("Start import")
        bb.accepted.connect(self.accept)
        bb.rejected.connect(self.reject)
        form.addRow(bb)
        self._engine_changed()

    def _subs_on(self):
        """Transcription will be skipped: the box is ticked and a cue file is set
        (ticked-but-empty lets the pipeline auto-detect again / fall back)."""
        return self.use_subs.isChecked() and bool(self.sub_path.text().strip())

    def _engine_changed(self):
        key = self.engine.currentData()
        subs = self._subs_on()
        # show only the fields relevant to the chosen engine — and none of them
        # when subtitles replace the whole transcribe hop
        self._vis(self.engine, not subs)
        self._vis(self.fw, (not subs) and key == "faster-whisper")
        self._vis(self.asr, (not subs) and key == "ollama")
        for w in (self.asr_url, self.asr_key, self.asr_om):
            self._vis(w, (not subs) and key == "openai-compat")
        self._vis(self.refresh, not subs)
        from mindmap.ai.asr import FasterWhisperBackend
        if not subs and key == "" and not os.environ.get("MINDMAP_ASR_URL") \
                and not FasterWhisperBackend.installed():
            self.engine.setItemText(
                0, "auto → Ollama (no faster-whisper / server found)")

    def _vis(self, widget, on):
        widget.setVisible(bool(on))
        lbl = self.layout().labelForField(widget)
        if lbl is not None:
            lbl.setVisible(bool(on))

    def _with_browse(self, edit, slot):
        from PySide6.QtWidgets import QHBoxLayout, QPushButton, QWidget
        row = QHBoxLayout()
        row.setContentsMargins(0, 0, 0, 0)
        btn = QPushButton("Browse…")
        btn.clicked.connect(lambda: slot(edit))
        row.addWidget(edit, 1)
        row.addWidget(btn)
        wrap = QWidget()
        wrap.setLayout(row)
        return wrap

    def _pick_out(self, edit):
        d = QFileDialog.getExistingDirectory(self, "Choose output folder",
                                             edit.text() or str(Path.home()))
        if d:
            edit.setText(d)

    def _pick_assets(self, edit):
        d = QFileDialog.getExistingDirectory(self, "Choose asset stub folder",
                                             edit.text() or str(Path.home()))
        if d:
            edit.setText(d)

    def _pick_sub(self, edit):
        start = edit.text() or str(Path(self.video).parent)
        f, _ = QFileDialog.getOpenFileName(
            self, "Choose subtitle file", start,
            "Subtitles (*.vtt *.srt);;All files (*)")
        if f:
            edit.setText(f)
            self.use_subs.setChecked(True)

    def values(self) -> dict:
        kind = self.engine.currentData()
        if kind == "ollama":
            model = self.asr.currentData() or None
        elif kind == "faster-whisper":
            model = self.fw.currentData() or None
        elif kind == "openai-compat":
            model = self.asr_om.text().strip() or None
        else:                                   # auto → let the resolver decide
            model = None
        return {
            "video": self.video,
            "out_dir": self.out_dir.text().strip() or str(analysis_dir(self.video)),
            "assets_dir": self.assets_dir.text().strip() or None,
            "asr_kind": kind or None,
            "asr_model": model,
            "asr_url": self.asr_url.text().strip() or None,
            "asr_key": self.asr_key.text().strip() or None,
            "chat_model": self.chat.currentData() or None,
            "refresh": self.refresh.isChecked(),
            # path when ticking with a file; None = ticking but auto-detect;
            # False = unticked, force real transcription
            "subtitles": ((self.sub_path.text().strip() or None)
                          if self.use_subs.isChecked() else False),
        }


# --------------------------------------------------------------------- mixin
class VideoImportMixin:
    """MainWindow helper; needs self.viewport, self.loading, self.scene_path,
    self.open_scene(), self.set_status() (window.py)."""

    def _probe_models(self):
        """Best-effort installed-model lists for the dialog (short timeout — a
        dead server just means the combos stay on auto-detect)."""
        from mindmap.ai.ollama import Client, _rank_asr, pick_chat
        try:
            names = Client(timeout=4.0).tags()
        except OllamaError:
            return [], []
        asr = _rank_asr(names)
        asr_set = set(asr)
        chat = []
        while True:
            got = pick_chat([n for n in names if n not in asr_set and n not in chat])
            if not got:
                break
            chat.append(got)
        return asr, chat

    def act_import_video(self, path: str | None = None):
        if getattr(self, "_video_thread", None) is not None and \
                self._video_thread.isRunning():
            self.set_status("a video import is already running (see progress)")
            return
        video = path or self._pick_video()
        if not video:
            return
        if not Path(video).exists():
            self.set_status(f"video not found: {video}")
            return
        asr, chat = self._probe_models()
        default_out = analysis_dir(video)
        if getattr(self, "scene_path", None):
            default_out = Path(self.scene_path).parent / "analysis"
        dlg = VideoImportDialog(self, video, asr_names=asr, chat_names=chat,
                                default_out=default_out)
        if dlg.exec() != QDialog.Accepted:
            self.set_status("video import cancelled")
            return
        self._start_video_job(dlg.values())

    def _pick_video(self):
        last = getattr(self, "_last_video_dir", None) or str(Path.home())
        path, _ = QFileDialog.getOpenFileName(
            self, "Import video", last, VIDEO_NAME_FILTER + ";;All files (*)")
        if path:
            self._last_video_dir = str(Path(path).parent)
        return path or None

    def _start_video_job(self, kwargs: dict):
        thread = QThread(self)
        worker = _VideoWorker(kwargs)
        worker.moveToThread(thread)
        thread.started.connect(worker.run)
        worker.stage.connect(self._on_video_stage)
        worker.log.connect(self._on_video_log)
        worker.done.connect(self._on_video_done)
        worker.failed.connect(self._on_video_fail)
        worker.done.connect(thread.quit)
        worker.failed.connect(thread.quit)
        thread.finished.connect(worker.deleteLater)
        thread.finished.connect(thread.deleteLater)
        self._video_thread, self._video_worker = thread, worker
        self._video_frac = 0.0
        thread.finished.connect(self._clear_video_thread)
        self.loading.begin("Importing video", Path(kwargs["video"]).name)
        subs = kwargs.get("subtitles")
        if subs and subs is not False:
            self.set_status(f"importing {Path(kwargs['video']).name} — transcript "
                            f"from {Path(str(subs)).name}, distilling locally "
                            "via Ollama")
        else:
            self.set_status(f"importing {Path(kwargs['video']).name} — this runs "
                            "locally via Ollama, and can take minutes")
        thread.start()

    def _clear_video_thread(self):
        self._video_thread = None
        self._video_worker = None

    def _on_video_stage(self, frac, label, detail):
        self._video_frac = max(getattr(self, "_video_frac", 0.0), frac)
        self.loading.set_stage(frac, label, detail or None)

    def _on_video_log(self, msg):
        # keep the overlay visibly alive during the slow distill pass: refresh
        # its detail line (and the status bar) without regressing the fraction
        self.set_status(msg)
        self.loading.set_stage(getattr(self, "_video_frac", 0.0), "", msg)

    def _on_video_done(self, result: dict):
        self.loading.finish("Map built")
        scene = result.get("scene")
        counts = result.get("counts", {})
        msg = (f"video → {Path(scene).name}: {counts.get('topics', 0)} topics, "
               f"{counts.get('links', 0)} links, {len(result.get('stubs', []))} "
               f"asset stubs + prompts")
        self.set_status(msg)
        if scene and Path(scene).exists():
            self.open_scene(scene)

    def _on_video_fail(self, message, hint):
        full = message + (f"\n\n{hint}" if hint else "")
        self.loading.fail(message)
        self.set_status(message + (f" — {hint}" if hint else ""))
        # A multi-minute job that dies must not pass silently: block for an ack.
        box = QMessageBox(self)
        box.setIcon(QMessageBox.Warning)
        box.setWindowTitle("Video import did not finish")
        box.setText(message)
        if hint:
            box.setInformativeText(hint)
        box.setStandardButtons(QMessageBox.Ok)
        box.exec()

    # ------------------------------------------------------- headless env boot
    def _maybe_auto_import_video(self):
        """MINDMAP_VIDEO_IMPORT=<video>[;<out.json>[;<subtitles.vtt>]] runs the
        import at boot (CI/automation). A subtitle path in slot 3 (or the
        MINDMAP_SUBTITLES env) replaces transcription; with neither, captions
        beside the video are still auto-detected. Blocking: the CLI/env path
        wants a finished scene, and a worker thread complicates the
        screenshot/perf exits."""
        env = os.environ.get("MINDMAP_VIDEO_IMPORT")
        if not env:
            return
        parts = [p for p in env.split(";") if p.strip()]
        if not parts:
            return
        video = parts[0]
        out_scene = parts[1] if len(parts) > 1 else None
        subs = (parts[2] if len(parts) > 2
                else os.environ.get("MINDMAP_SUBTITLES")) or None
        try:
            res = ai_pipeline.run(video, out_scene=out_scene, subtitles=subs,
                                  log=lambda m: self.set_status(m))
        except (ai_pipeline.PipelineError, OllamaError, ai_audio.AudioError) as e:
            self.set_status(f"video import failed: {e}")
            return
        if res.get("scene"):
            self.open_scene(res["scene"], staged=True)

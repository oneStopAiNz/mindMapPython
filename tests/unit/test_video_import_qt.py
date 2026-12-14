"""MainWindow video-import wiring (offscreen Qt).

Checks the pieces that can break silently: the File-menu action exists, a
dropped video is routed by the drop handler, the settings dialog returns the
pipeline kwargs, and the worker relays a successful pipeline to open_scene —
all with the heavy pipeline.run monkeypatched so no Ollama/ffmpeg is touched.
"""

import os
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest

pytest.importorskip("PySide6")

from PySide6.QtGui import QAction                    # noqa: E402
from PySide6.QtWidgets import QPushButton            # noqa: E402


@pytest.fixture(scope="module")
def win(qapp):
    from mindmap.app.window import MainWindow
    w = MainWindow()
    w.show()
    yield w
    w.close()


def test_file_menu_action_and_header_button(win):
    assert callable(win.act_import_video)
    vids = [a for a in win.findChildren(QAction) if "Import Video" in a.text()]
    assert vids and "Ctrl+Shift+V" in vids[0].shortcut().toString()
    header = [b.text() for b in win.findChildren(QPushButton)]
    assert "IMPORT VIDEO" in header


def test_is_video_and_analysis_dir():
    from mindmap.app.videoimport import analysis_dir, is_video_path
    assert is_video_path("clip.mp4") and is_video_path("CLIP.MKV")
    assert not is_video_path("model.glb")
    assert analysis_dir("/x/y/clip.mp4").name == "analysis"


def test_dialog_values(tmp_path, qapp):
    from mindmap.app.videoimport import VideoImportDialog
    dlg = VideoImportDialog(None, str(tmp_path / "reef.mp4"),
                            asr_names=["whisper:tiny"],
                            chat_names=["qwen3:1b"],
                            default_out=tmp_path / "analysis")
    v = dlg.values()
    assert v["video"].endswith("reef.mp4")
    assert v["out_dir"].endswith("analysis")
    # default engine is 'auto' → no forced model, resolver decides at run time
    assert v["asr_kind"] is None and v["asr_model"] is None
    assert v["chat_model"] is None
    # choosing the Ollama engine surfaces its model selection
    idx = next(i for i in range(dlg.engine.count())
               if dlg.engine.itemData(i) == "ollama")
    dlg.engine.setCurrentIndex(idx)
    dlg.asr.setCurrentText("whisper:tiny")
    assert dlg.values()["asr_model"] == "whisper:tiny"
    # choosing the OpenAI-compat engine surfaces url/key/model
    idx = next(i for i in range(dlg.engine.count())
               if dlg.engine.itemData(i) == "openai-compat")
    dlg.engine.setCurrentIndex(idx)
    dlg.asr_url.setText("http://localhost:8000")
    dlg.asr_om.setText("whisper-large-v3-turbo")
    vv = dlg.values()
    assert vv["asr_kind"] == "openai-compat"
    assert vv["asr_url"] == "http://localhost:8000"
    assert vv["asr_model"] == "whisper-large-v3-turbo"


def test_worker_run_emits_done_and_error(qapp):
    # the QThread is a thin wrapper; test the worker object's run() directly so
    # the relay logic is deterministic and no real thread is spawned in CI
    from mindmap.ai import pipeline as pl
    from mindmap.app.videoimport import _VideoWorker

    results, errs = [], []
    worker = _VideoWorker({"video": "x.mp4"})
    worker.done.connect(results.append)
    worker.failed.connect(lambda m, h: errs.append(m))

    def fake_run(**kwargs):
        return {"scene": "out.json", "counts": {"topics": 9}, "stubs": [1]}
    orig = pl.run
    pl.run = fake_run
    try:
        worker.run()
    finally:
        pl.run = orig
    assert results and results[0]["scene"] == "out.json"
    assert not errs

    def boom(**kwargs):
        raise pl.PipelineError("no speech found")
    pl.run = boom
    try:
        w2 = _VideoWorker({"video": "y.mp4"})
        w2.failed.connect(lambda m, h: errs.append(m))
        w2.run()
    finally:
        pl.run = orig
    assert any("no speech" in e for e in errs)
    assert len(results) == 1                    # error path did not also emit done


def test_done_slot_opens_scene(win, monkeypatch, tmp_path):
    opened = {}
    monkeypatch.setattr(win, "open_scene", lambda p, **k: opened.update(scene=p))
    real = tmp_path / "reef.json"
    real.write_text("{}", encoding="utf-8")
    win._on_video_done({"scene": str(real),
                        "counts": {"topics": 12, "links": 20}, "stubs": [1, 2]})
    assert opened.get("scene") == str(real)

    # a missing file must not call open_scene
    opened.clear()
    win._on_video_done({"scene": str(tmp_path / "missing.json"),
                        "counts": {}, "stubs": []})
    assert "scene" not in opened

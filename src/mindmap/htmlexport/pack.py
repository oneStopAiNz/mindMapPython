"""Package the export: metadata JSON + binary blob -> standalone HTML.

Layout of the generated file (all parts inline — no network, no fetch, no
external scripts):

    <style>   …inline CSS…
    <script>  …each viewer JS module, concatenated in order…
    <script id="mm-meta" type="application/json"> …scene metadata (gzip+b64) …
    <script id="mm-bin"  type="text/plain">      …geometry/textures (gzip+b64) …

The binary blob is streamed through the base64 encoder in fixed chunks so a
multi-hundred-megabyte export never doubles peak memory. ``split`` mode moves
that blob next to the HTML (``<name>.bin``) and points the metadata at it —
the HTML stays tiny, but the pair must travel together.
"""

from __future__ import annotations

import json
import zlib
from pathlib import Path

STATIC = Path(__file__).resolve().parent / "static"
JS_ORDER = ("mm-math.js", "mm-shaders.js", "mm-gl.js", "mm-payload.js",
            "mm-camera.js", "mm-pick.js", "mm-splat.js", "mm-walk.js",
            "mm-scene.js", "mm-viewer.js")
_CHUNK = 3 * 1024 * 1024          # base64-safe chunk (multiple of 3)


def _read_static() -> tuple:
    css = (STATIC / "mm.css").read_text(encoding="utf-8")
    js = "\n".join((STATIC / name).read_text(encoding="utf-8")
                   for name in JS_ORDER)
    return css, js


def _gzip_bytes(data: bytes) -> bytes:
    co = zlib.compressobj(6, zlib.DEFLATED, 16 + zlib.MAX_WBITS)
    out = bytearray()
    for i in range(0, len(data), 8 << 20):
        out += co.compress(data[i:i + (8 << 20)])
    out += co.flush()
    return bytes(out)


def _b64_stream_write(fh, data: bytes) -> None:
    from binascii import b2a_base64
    for i in range(0, len(data), _CHUNK):
        fh.write(b2a_base64(data[i:i + _CHUNK], newline=False).decode("ascii"))


def write_html(out_path: Path, meta: dict, bin_bytes: bytes, mode: str) -> dict:
    """Emit the viewer. Returns size stats (bytes)."""
    css, js = _read_static()
    bin_name = out_path.stem + ".bin"
    if mode == "split":
        meta["bin"] = {"src": "file", "file": bin_name, "len": len(bin_bytes)}
    else:
        meta["bin"] = {"src": "embed", "len": len(bin_bytes)}
    meta_json = json.dumps(meta, separators=(",", ":"))
    meta_gz = _gzip_bytes(meta_json.encode("utf-8"))
    bin_gz = _gzip_bytes(bin_bytes) if len(bin_bytes) else b""

    if mode == "split":
        (out_path.parent / bin_name).write_bytes(bin_gz)

    head = _html_head(out_path.stem, css, js)
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(head)
        fh.write('<script id="mm-meta" type="text/plain">')
        _b64_stream_write(fh, meta_gz)
        fh.write('</script>\n')
        if mode == "split":
            fh.write(f'<script>window.MM_BIN_FILE={json.dumps(bin_name)};'
                     f'window.MM_BIN_RAW={len(bin_bytes)};</script>\n')
        else:
            fh.write('<script id="mm-bin" type="text/plain">')
            _b64_stream_write(fh, bin_gz)
            fh.write('</script>\n')
        fh.write(_html_tail())
    return {"htmlBytes": out_path.stat().st_size,
            "binBytes": len(bin_bytes), "binGzBytes": len(bin_gz),
            "metaJsonBytes": len(meta_json)}


def _html_head(title: str, css: str, js: str) -> str:
    esc = (title.replace("&", "&amp;").replace("<", "&lt;"))
    return (
        "<!DOCTYPE html>\n<html lang=\"en\">\n<head>\n<meta charset=\"utf-8\">\n"
        "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        f"<title>MindMap viewer — {esc}</title>\n"
        "<!-- Self-sustainable MindMap export: scenes, sub-scenes, GLB geometry,\n"
        "     textures, Gaussian splat captures and colours are embedded; nothing\n"
        "     is fetched from a network.\n"
        "     Read & navigate only: o = sub-scene, f = focus, mouse camera, "
        "Alt+Left/Home/Right. -->\n"
        f"<style>\n{css}\n</style>\n</head>\n<body>\n"
        '<div id="mm-app"><canvas id="mm-canvas" tabindex="0"></canvas>'
        '<div id="mm-scene"></div><div id="mm-status"></div>'
        '<div id="mm-strip"></div>'
        '<div id="mm-lb"><div id="mm-lbcap"></div>'
        '<img id="mm-lbimg" draggable="false" alt="">'
        '<div id="mm-lbhint">←/→ browse · wheel zoom at cursor · drag pan · '
        '+/- step · 0 fit · 1 1:1 · Esc close</div></div>'
        '<div id="mm-help"><b>MindMap viewer</b> (read-only)<br>'
        'left-drag pan · middle-drag up/down · right-drag orbit · wheel dolly<br>'
        'click select · shift+click multi-select · double-click fly<br>'
        '<b>f</b> focus selection · <b>o</b> open sub-scene · '
        '<b>i</b> attached images<br>'
        '<b>/</b> walk mode — WASD + Q/E rise/sink, Shift sprint, '
        'right-drag look<br>'
        'walk: <b>Ctrl+click</b> picks a splat pivot · '
        '<b>Ctrl+double-click</b> walks to it · wheel/+/- speed<br>'
        '<b>Esc/Backspace</b> back to the parent scene · Alt+←/→/Home history<br>'
        '3D models and Gaussian splats render exactly as in the app<br>'
        'press H to hide this panel</div>'
        '<div id="mm-boot"><div id="mm-bootmsg">Decoding embedded scene…'
        '</div></div>\n'
        f"<script>\n{js}\n</script>\n")


def _html_tail() -> str:
    return "</body>\n</html>\n"

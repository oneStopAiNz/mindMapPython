"""Subtitle-file ingestion for the video importer (2026-12-21).

Lecture downloads almost always arrive WITH captions (yt-dlp saves a `.vtt`
next to the `.mp4`), and captions already ARE a timestamped transcript — running
whisper over them again is pure waste. This module reads those files into the
exact segment shape the ASR backends return,

    [(start_seconds, text), ...]

so mindmap.ai.pipeline can skip ffmpeg + transcription entirely and distill
straight from the cues. Two jobs: ``find()`` locates the subtitle file that
belongs to a video, ``load()``/``parse_text()`` turns it into segments.

VTT and SRT share one cue grammar (``start --> end`` line + text lines until a
blank one), so a single line-based parser covers both. Tolerates what real
downloads actually contain: `WEBVTT` header fields, cue identifiers, NOTE /
STYLE blocks, `align:`/`position:` settings after the arrow, comma-milliseconds
(SRT), multi-line cues, `<c.…>`/`<00:…>`/`<v Speaker>` inline tags, speaker
dashes, BOMs and CRLF. Qt-free, stdlib-only, unit-testable headless.
"""

from __future__ import annotations

import re
from pathlib import Path

SUBTITLE_EXTS = (".vtt", ".srt")

# hh:mm:ss(.mmm) | mm:ss(.mmm); '.' or ',' millis (SRT style)
_TC = r"\d{1,3}(?::\d{1,2}){1,2}(?:[.,]\d{1,3})?"
_CUE = re.compile(rf"({_TC})\s*-->\s*({_TC})")
_TAG = re.compile(r"<[^>]*>")                    # <c.l0000> <00:00:01.29> <v Ann>
_DASH = re.compile(r"^[-\u2013\u2014]\s*")       # speaker-change dash in cue lines


def _seconds(tc: str) -> float:
    """'hh:mm:ss,ddd' | 'mm:ss.ddd' → float seconds."""
    v = 0.0
    for part in tc.replace(",", ".").split(":"):
        v = v * 60 + float(part)
    return v


def _clean_line(line: str) -> str:
    s = _TAG.sub(" ", line.replace("\\N", " ").replace("\\n", " "))
    s = _DASH.sub("", s.strip())
    return re.sub(r"\s+", " ", s).strip()


def parse_text(text: str) -> list:
    """VTT/SRT text → [(t0, cue text)] sorted by time. Header fields, NOTE /
    STYLE / REGION blocks, cue identifiers and inline timing tags are dropped;
    multi-line cues join; consecutive identical cues (rolling auto-captions)
    collapse to the first. Returns [] for anything without readable cues."""
    segs, prev = [], ""
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    i, n = 0, len(lines)
    while i < n:
        m = _CUE.match(lines[i].strip())
        i += 1
        if not m:
            continue                       # header / id / note / blank line
        try:
            t0 = _seconds(m.group(1))
        except ValueError:
            continue
        buf = []
        while i < n:                       # collect text until blank or next cue
            nxt = lines[i].strip()
            if not nxt or _CUE.match(nxt):
                break
            cue = _clean_line(nxt)
            if cue:
                buf.append(cue)
            i += 1
        text_cue = " ".join(buf).strip()
        key = text_cue.casefold()
        if text_cue and key != prev:
            segs.append((t0, text_cue))
            prev = key
    segs.sort(key=lambda s: s[0])
    return segs


def load(path) -> list:
    """Read + parse a .vtt/.srt file into segments ([] when unreadable)."""
    try:
        text = Path(path).read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        return []
    return parse_text(text)


def find(video) -> Path | None:
    """Locate the subtitle file that belongs to `video`, searching its folder
    — downloaded names rarely match the file name (a 'lectureJepa.mp4' may ship
    as 'Yann LeCun | … [id].en-hash.vtt'). Preference: exact same stem → stem
    prefix → a single subtitle file in the folder. With several unrelated
    files we refuse to guess a language (the import dialog browses instead)."""
    video = Path(video)
    try:
        cands = sorted((p for p in video.parent.iterdir()
                        if p.is_file() and p.suffix.lower() in SUBTITLE_EXTS),
                       key=lambda p: p.name.lower())
    except OSError:
        return None
    stem = video.stem.lower()
    for p in cands:
        if p.stem.lower() == stem:
            return p
    for p in cands:
        if p.stem.lower().startswith(stem):
            return p
    return cands[0] if len(cands) == 1 else None

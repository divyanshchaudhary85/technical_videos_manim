"""Parse NARRATION.md into timed cues — the single source of truth for audio.

Every `**[M:SS]** text…` line in the script becomes one cue. Because the Manim
scenes call `self.sync()` on those same timestamps, a cue's start time is also
the moment its animation beat begins: align audio to these numbers and the
voiceover is locked to the picture by construction.

    from narration_cues import load_cues
    for c in load_cues():
        print(c.start, c.end, c.text)
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "NARRATION.md"

CUE_RE = re.compile(r"^\*\*\[(\d+):(\d{2})\]\*\*\s*(.*)$")
SEG_RE = re.compile(r"^##\s+(S\d+)\s*·\s*(.+?)\s*\(")
VIDEO_END = 700.0  # 11:40 — the scripted end of the film


@dataclass
class Cue:
    start: float          # seconds from the top of the video
    end: float            # next cue's start (or VIDEO_END for the last)
    text: str             # spoken words, markdown stripped
    segment: str          # e.g. "S04"
    segment_title: str

    @property
    def window(self) -> float:
        return max(0.4, self.end - self.start)


def _clean(raw: str) -> str:
    """Markdown → speakable text (and drop non-spoken staging notes)."""
    t = raw.strip()
    t = re.sub(r"\[[^\]]*\]", "", t)        # [END], staging notes
    t = t.replace("**", "").replace("*", "").replace("_", "")
    t = t.replace("…", "... ").replace("—", ", ").replace("–", "-")
    t = re.sub(r"\s+", " ", t).strip()
    return t


def load_cues(script: Path | str = SCRIPT) -> list[Cue]:
    seg, seg_title = "", ""
    rows: list[tuple[float, str, str, str]] = []
    for line in Path(script).read_text(encoding="utf-8").splitlines():
        m = SEG_RE.match(line)
        if m:
            seg, seg_title = m.group(1), m.group(2)
            continue
        m = CUE_RE.match(line)
        if not m:
            continue
        start = int(m.group(1)) * 60 + int(m.group(2))
        text = _clean(m.group(3))
        if text:
            rows.append((float(start), text, seg, seg_title))

    cues: list[Cue] = []
    for i, (start, text, s, st) in enumerate(rows):
        end = rows[i + 1][0] if i + 1 < len(rows) else VIDEO_END
        cues.append(Cue(start, max(end, start + 0.5), text, s, st))
    return cues


def to_srt(cues: list[Cue]) -> str:
    """Subtitle file — useful on its own, and as a captions track."""
    def ts(t: float) -> str:
        h, rem = divmod(t, 3600)
        m, s = divmod(rem, 60)
        return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int((s % 1) * 1000):03d}"

    out = []
    for i, c in enumerate(cues, 1):
        out.append(f"{i}\n{ts(c.start)} --> {ts(max(c.start + 1.2, c.end - 0.15))}\n{c.text}\n")
    return "\n".join(out)


if __name__ == "__main__":
    cs = load_cues()
    words = sum(len(c.text.split()) for c in cs)
    print(f"{len(cs)} cues, {words} words, ends {cs[-1].end:.0f}s")
    for c in cs[:3]:
        print(f"  [{c.start:6.1f}–{c.end:6.1f}] {c.segment}: {c.text[:64]}…")

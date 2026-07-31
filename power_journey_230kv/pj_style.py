"""Shared visual language for *The Journey from 230 kV to Your Street*.

Single source of truth for the palette, typography and the recurring motifs
described in STORYBOARD.md §0 (question chip, WITHOUT-IT card, glow, chips).
Every scene does `from pj_style import *`.
"""

from __future__ import annotations

import numpy as np
from manim import *

# ---------------------------------------------------------------------------
# Palette (STORYBOARD.md §0.1)
# ---------------------------------------------------------------------------

BG = ManimColor("#0B0E14")          # near-black with a breath of blue
INK = ManimColor("#ECEFF4")         # primary text / focused outlines
INK_DIM = ManimColor("#8A93A6")     # secondary labels
GRID_DIM = ManimColor("#2A3140")    # ground lines, rulers, inactive parts
HV = ManimColor("#FF7B54")          # everything at 230 kV
LV = ManimColor("#2EC4B6")          # everything at 4 kV
ELEC_BLUE = ManimColor("#58C4DD")   # neutral electrical accents / signals
SOFT_YELLOW = ManimColor("#F7D060")  # equations, energy, emphasis
SAFE_GREEN = ManimColor("#7EC96E")  # ground/earth, safe states, ticks
DANGER = ManimColor("#FC6255")      # faults, danger, WITHOUT-IT
STEEL = ManimColor("#7A8699")       # towers, tanks, structures
COPPER = ManimColor("#D9935B")      # windings
FLUX_PURPLE = ManimColor("#C792EA")  # magnetic flux
LIGHTNING_Y = ManimColor("#FFF3A6")  # lightning & surge waves

config.background_color = BG

# ---------------------------------------------------------------------------
# Small typography helpers
# ---------------------------------------------------------------------------

try:  # clean sans everywhere; fall back gracefully if the font is absent
    import manimpango
    TEXT_FONT = "DejaVu Sans" if "DejaVu Sans" in manimpango.list_fonts() else ""
except Exception:  # pragma: no cover
    TEXT_FONT = ""


def T(s: str, font_size: float = 26, color=INK, **kw) -> Text:
    """Project-standard Text: always the same sans face. Use instead of Text."""
    return Text(s, font=TEXT_FONT, font_size=font_size, color=color, **kw)


def label(s: str, size: float = 26, color=INK_DIM, slant=NORMAL, weight=NORMAL) -> Text:
    return T(s, font_size=size, color=color, slant=slant, weight=weight)


def eq(*tex: str, size: float = 40, color=SOFT_YELLOW, **kw) -> MathTex:
    return MathTex(*tex, font_size=size, color=color, **kw)


def chip(s: str, color=INK_DIM, size: float = 22, fill=None, pad: float = 0.14) -> VGroup:
    """A small rounded label chip: the video's standard way to show a value."""
    t = T(s, font_size=size, color=color)
    box = RoundedRectangle(
        corner_radius=0.09,
        width=t.width + 2 * pad + 0.1,
        height=t.height + 2 * pad,
        stroke_color=color, stroke_width=1.6, stroke_opacity=0.7,
        fill_color=fill if fill is not None else BG, fill_opacity=0.85,
    ).move_to(t)
    return VGroup(box, t)


def voltage_chip(s: str, color) -> VGroup:
    return chip(s, color=color, size=24)


def legend_chips() -> VGroup:
    """The persistent HV/LV legend introduced in S02 (top-left)."""
    def item(col, txt):
        sq = Square(0.16, fill_color=col, fill_opacity=1, stroke_width=0)
        return VGroup(sq, T(txt, font_size=20, color=INK_DIM)).arrange(RIGHT, buff=0.1)
    return VGroup(item(HV, "230 kV"), item(LV, "4 kV")).arrange(RIGHT, buff=0.4)


# ---------------------------------------------------------------------------
# Glow (STORYBOARD.md §0.2) — layered strokes behind a VMobject
# ---------------------------------------------------------------------------


def glow(vm: VMobject, color=None, layers: int = 4, max_width: float = 14,
         opacity: float = 0.24) -> VGroup:
    """Return soft glow layers to place *behind* `vm` (does not include `vm`)."""
    color = color if color is not None else vm.get_stroke_color()
    core_w = max(vm.get_stroke_width(), 1.5)
    out = VGroup()
    for i in range(layers, 0, -1):
        w = core_w + (max_width - core_w) * i / layers
        layer = vm.copy().clear_updaters()
        layer.set_fill(opacity=0)
        layer.set_stroke(color, width=w, opacity=opacity * (1 - (i - 1) / layers) ** 1.5)
        out.add(layer)
    return out


def glowing(vm: VMobject, color=None, **kw) -> VGroup:
    """Glow layers + the mobject itself, as one group (glow behind)."""
    return VGroup(glow(vm, color, **kw), vm)


# ---------------------------------------------------------------------------
# Recurring motifs (STORYBOARD.md §0.3)
# ---------------------------------------------------------------------------


def q_chip(question: str, width_hint: float = 7.5) -> VGroup:
    """Segment-opening question, italic, with a thin self-drawing underline.

    Position it yourself (usually `.to_corner(UL)` relative to the current
    camera framing); animate with `Write(q[0]), Create(q[1])`.
    """
    t = T(question, font_size=27, color=INK, slant=ITALIC)
    if t.width > width_hint:
        t.scale_to_fit_width(width_hint)
    rule = Line(t.get_corner(DL) + 0.12 * DOWN, t.get_corner(DR) + 0.12 * DOWN,
                stroke_color=SOFT_YELLOW, stroke_width=2.4, stroke_opacity=0.9)
    return VGroup(t, rule)


def vignette(frame: Mobject | None = None, color=DANGER, opacity: float = 0.32) -> VGroup:
    """Red edge-vignette for WITHOUT-IT beats, sized to the camera frame."""
    if frame is not None:
        w, h, c = frame.width, frame.height, frame.get_center()
    else:
        w, h, c = config.frame_width, config.frame_height, ORIGIN
    band = Rectangle(width=w * 1.02, height=h * 1.02)
    band.set_fill(opacity=0).set_stroke(color, width=90 * (h / config.frame_height),
                                        opacity=opacity)
    return VGroup(band).move_to(c)


def whatif_caption(text: str, frame: Mobject | None = None) -> VGroup:
    """`WITHOUT IT: …` caption, bottom-center of the (camera) frame."""
    if frame is not None:
        bottom, scale = frame.get_bottom(), frame.height / config.frame_height
    else:
        bottom, scale = config.frame_height / 2 * DOWN, 1.0
    head = T("WITHOUT IT", font_size=21, color=DANGER, weight=BOLD)
    body = T(text, font_size=24, color=INK)
    g = VGroup(head, body).arrange(RIGHT, buff=0.3)
    g.scale(scale).move_to(bottom + UP * 0.55 * scale)
    return g


def tick(color=SAFE_GREEN, size: float = 0.3) -> VMobject:
    v = VMobject(stroke_color=color, stroke_width=5)
    v.set_points_as_corners([LEFT * 0.4 + DOWN * 0.05, LEFT * 0.12 + DOWN * 0.32, RIGHT * 0.45 + UP * 0.38])
    return v.scale(size / 0.45)


def cross(color=DANGER, size: float = 0.26) -> VGroup:
    a = Line(UL, DR, stroke_color=color, stroke_width=5)
    b = Line(UR, DL, stroke_color=color, stroke_width=5)
    return VGroup(a, b).scale(size / 1.0)


# ---------------------------------------------------------------------------
# Deterministic jitter (renders must be reproducible)
# ---------------------------------------------------------------------------


def rng(seed: int) -> np.random.Generator:
    return np.random.default_rng(seed & 0x7FFFFFFF)


# ---------------------------------------------------------------------------
# Hidden internals: stash target styles now, reveal them later
# (plain set_opacity(1) would also raise fill opacities and flood shapes white)
# ---------------------------------------------------------------------------


def hide_stashed(vm: VMobject) -> VMobject:
    """Record each family member's stroke/fill opacity, then make it invisible.

    Two passes: a parent's set_opacity(0) cascades to children, so all styles
    must be recorded before anything is hidden.
    """
    family = vm.get_family()
    for sm in family:
        try:
            sm._stash_style = (sm.get_stroke_opacity(), sm.get_fill_opacity())
        except Exception:
            sm._stash_style = (1.0, 0.0)
    for sm in family:
        sm.set_opacity(0)
    return vm


def stashed_target(vm: VMobject) -> VMobject:
    t = vm.copy().clear_updaters()
    for sm in t.get_family():
        so, fo = getattr(sm, "_stash_style", (1.0, 0.0))
        sm.set_stroke(opacity=so)
        sm.set_fill(opacity=fo)
    return t


def unhide(vm: VMobject) -> VMobject:
    """Instantly restore styles recorded by hide_stashed()."""
    for sm in vm.get_family():
        so, fo = getattr(sm, "_stash_style", (None, None))
        if so is not None:
            sm.set_stroke(opacity=so)
            sm.set_fill(opacity=fo)
    return vm


def reveal(vm: VMobject, run_time: float = 1.0) -> Animation:
    """Animation fading hidden internals up to their stashed styles, in place."""
    return Transform(vm, stashed_target(vm), run_time=run_time)


def jagged_line(p1, p2, seed: int = 0, n: int = 9, amp: float = 0.14,
                color=LIGHTNING_Y, width: float = 3.0) -> VMobject:
    """A lightning/arc polyline from p1 to p2 with deterministic jitter."""
    p1, p2 = np.array(p1, float), np.array(p2, float)
    r = rng(seed)
    d = p2 - p1
    L = np.linalg.norm(d)
    if L < 1e-6:
        return VMobject(stroke_color=color, stroke_width=width)
    perp = np.array([-d[1], d[0], 0]) / L
    pts = [p1]
    for i in range(1, n):
        t = i / n
        wig = (r.random() - 0.5) * 2 * amp * np.sin(np.pi * t) ** 0.5
        pts.append(p1 + d * t + perp * wig)
    pts.append(p2)
    v = VMobject(stroke_color=color, stroke_width=width)
    v.set_points_as_corners(pts)
    return v


def electric_arc(p1, p2, seed: int = 0, color=LIGHTNING_Y, hot=WHITE) -> VGroup:
    """A glowing, flickery arc (rebuild each frame with a new seed to flicker)."""
    core = jagged_line(p1, p2, seed, n=11, amp=0.11, color=hot, width=2.6)
    halo = jagged_line(p1, p2, seed + 1, n=7, amp=0.16, color=color, width=6.0)
    halo.set_stroke(opacity=0.5)
    wide = jagged_line(p1, p2, seed + 2, n=5, amp=0.2, color=color, width=12.0)
    wide.set_stroke(opacity=0.18)
    return VGroup(wide, halo, core)


class FrameTick:
    """A per-frame counter for deterministic flicker inside always_redraw."""

    def __init__(self, start: int = 0):
        self.i = start

    def __call__(self) -> int:
        self.i += 1
        return self.i


# ---------------------------------------------------------------------------
# Waveform sampler (scope panels, AC waves)
# ---------------------------------------------------------------------------


def wave(fn, x0: float, x1: float, y0: float = 0.0, color=ELEC_BLUE,
         width: float = 3.0, samples: int = 160, x_at=None) -> VMobject:
    """Sample y = fn(x) into a polyline; `x_at` maps math-x to scene-x."""
    xs = np.linspace(x0, x1, samples)
    x_at = x_at if x_at is not None else (lambda x: x)
    pts = [np.array([x_at(x), y0 + fn(x), 0.0]) for x in xs]
    v = VMobject(stroke_color=color, stroke_width=width)
    v.set_points_as_corners(pts)
    v.make_smooth()
    return v


# ---------------------------------------------------------------------------
# Base scene
# ---------------------------------------------------------------------------


class PJScene(MovingCameraScene):
    """Base for all journey scenes: dark background + shared conveniences."""

    def setup(self):
        super().setup()
        self.camera.background_color = BG
        self._t0 = self.renderer.time

    @property
    def frame(self):
        return self.camera.frame

    @property
    def t(self) -> float:
        """Seconds of scene time elapsed so far."""
        return self.renderer.time - self._t0

    def sync(self, t: float):
        """Wait until narration cue `t` (seconds from scene start).

        Scenes call this at every `[m:ss]` cue from NARRATION.md, so animation
        blocks may run shorter than the voiceover without drifting. If the
        animations overran the cue, this is a no-op (small drift is absorbed
        at the next cue).
        """
        dt = t - self.t
        if dt > 1 / 30:
            self.wait(dt)

    def fit(self, m: Mobject, extra: float = 1.0) -> Mobject:
        """Scale a label/chip so it reads the same size at any camera zoom."""
        return m.scale(self.frame.height / config.frame_height * extra)

    def in_frame(self, m: Mobject, relx: float, rely: float) -> Mobject:
        """Place at relative frame coords: relx/rely ∈ [-1, 1] (edges) at zoom."""
        f = self.frame
        m.move_to(f.get_center() + RIGHT * relx * f.width / 2 + UP * rely * f.height / 2)
        return m

    def show_q(self, question: str, corner=UL, buff: float = 0.55) -> VGroup:
        q = q_chip(question)
        scale = self.frame.height / config.frame_height
        q.scale(scale).move_to(
            self.frame.get_corner(corner) + (DR if (corner == UL).all() else DL) * buff * scale
            , aligned_edge=corner)
        self.play(Write(q[0], run_time=1.1), Create(q[1], run_time=0.7))
        return q

    def whatif_in(self, caption_text: str) -> VGroup:
        """Fade in the red vignette + caption; returns the group to fade out."""
        vin = vignette(self.frame)
        cap = whatif_caption(caption_text, self.frame)
        self.play(FadeIn(vin, run_time=0.5), FadeIn(cap, shift=UP * 0.2, run_time=0.5))
        return VGroup(vin, cap)

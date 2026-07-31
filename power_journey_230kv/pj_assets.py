"""Device builders, flow machinery and the single-line diagram for the
*230 kV → your street* journey (see STORYBOARD.md for where each is used).

Conventions
-----------
- Builders return `VGroup`s centered near ORIGIN at a "natural" size; scenes
  scale and place them. Named sub-parts are exposed as attributes
  (e.g. `tower.arm_pts`, `xfmr.hv_coil`) so scenes can animate them.
- Anything that must move each frame (power-flow dots, flux dashes) is an
  updater-driven VGroup; add it to the scene and it runs during waits.
- All jitter is deterministic (seeded) so renders are reproducible.
"""

from __future__ import annotations

import numpy as np
from manim import *

from pj_style import (BG, INK, INK_DIM, GRID_DIM, HV, LV, ELEC_BLUE, SOFT_YELLOW,
                      SAFE_GREEN, DANGER, STEEL, COPPER, FLUX_PURPLE, LIGHTNING_Y,
                      T, glow, jagged_line, rng, hide_stashed)

OIL_BLUE = ManimColor("#33415C")

# ===========================================================================
# Flow machinery
# ===========================================================================


class DotFlow(VGroup):
    """Glowing dots drifting along a path — the video's symbol for power flow.

    `rate` is fraction-of-path per second. `span` restricts dots to a
    sub-interval of the path (used when one path carries two voltage colors).
    Dot count encodes current density (S01, S08).
    """

    def __init__(self, path: VMobject, n: int = 10, rate: float = 0.10,
                 color=HV, radius: float = 0.05, span=(0.0, 1.0),
                 fade_edges: bool = True):
        super().__init__()
        self.path, self.rate, self.span = path, rate, span
        self.fade_edges = fade_edges
        self._base = [i / n for i in range(n)]
        self._t = 0.0
        for _ in self._base:
            halo = Dot(radius=radius * 2.4, color=color, fill_opacity=0.22)
            core = Dot(radius=radius, color=color, fill_opacity=1.0)
            self.add(VGroup(halo, core))
        self._place()
        self.add_updater(DotFlow._advance)

    def _place(self):
        a0, a1 = self.span
        for base, dot in zip(self._base, self.submobjects):
            frac = (base + self._t * self.rate) % 1.0
            a = a0 + frac * (a1 - a0)
            dot.move_to(self.path.point_from_proportion(np.clip(a, 0, 1)))
            if self.fade_edges:
                edge = min(frac, 1 - frac)
                op = np.clip(edge / 0.06, 0, 1)
                dot[0].set_fill(opacity=0.22 * op)
                dot[1].set_fill(opacity=1.0 * op)

    def _advance(self, dt: float):
        self._t += dt
        self._place()


class FluxDashes(VGroup):
    """Short dashes circulating along a (closed) path — magnetic flux.

    `rate` may be a float or a callable t -> signed rate, letting the flux
    reverse direction rhythmically to depict AC (S08).
    """

    def __init__(self, path: VMobject, n: int = 16, dash: float = 0.10,
                 color=FLUX_PURPLE, width: float = 3.6, rate=0.10):
        super().__init__()
        self.path, self.dash, self.rate = path, dash, rate
        self._offset, self._t = 0.0, 0.0
        self._base = [i / n for i in range(n)]
        for _ in self._base:
            self.add(Line(ORIGIN, RIGHT * 0.01, stroke_color=color,
                          stroke_width=width, stroke_opacity=0.9))
        self._place()
        self.add_updater(FluxDashes._advance)

    def _seg(self, a: float):
        length = max(self.path.get_arc_length(), 1e-6)
        da = self.dash / length
        p1 = self.path.point_from_proportion(a % 1.0)
        p2 = self.path.point_from_proportion((a + da) % 1.0)
        return p1, p2

    def _place(self):
        for base, seg in zip(self._base, self.submobjects):
            p1, p2 = self._seg(base + self._offset)
            if np.linalg.norm(p2 - p1) < self.dash * 3:  # skip wrap frame
                seg.put_start_and_end_on(p1, p2)

    def _advance(self, dt: float):
        self._t += dt
        r = self.rate(self._t) if callable(self.rate) else self.rate
        self._offset += r * dt
        self._place()


def traveling_bump(x_tracker: ValueTracker, x_min: float, x_max: float, y,
                   amp: float = 0.55, sigma: float = 0.35, color=LIGHTNING_Y,
                   width: float = 4.0):
    """A surge wave: a gaussian bump riding a span (S03 → S04).

    `y` is the baseline — a float for a straight span, or a callable y(x)
    to ride a sagging conductor.
    """
    y_fn = y if callable(y) else (lambda x: y)

    def build():
        x0 = x_tracker.get_value()
        xs = np.linspace(x_min, x_max, 220)
        pts = [np.array([x, y_fn(x) + amp * np.exp(-((x - x0) / sigma) ** 2), 0]) for x in xs]
        v = VMobject(stroke_color=color, stroke_width=width)
        v.set_points_as_corners(pts)
        v.make_smooth()
        halo = v.copy().set_stroke(color, width=width * 3.2, opacity=0.22)
        return VGroup(halo, v)

    return always_redraw(build)


# ===========================================================================
# Tiny world glyphs
# ===========================================================================


def plant_glyph() -> VGroup:
    hall = Rectangle(width=1.3, height=0.7, stroke_color=STEEL, stroke_width=2.5)
    stack = Rectangle(width=0.22, height=0.65, stroke_color=STEEL, stroke_width=2.5)
    stack.next_to(hall, UP, buff=0).align_to(hall, LEFT).shift(RIGHT * 0.12)
    bolt = jagged_line(UP * 0.18, DOWN * 0.18, seed=7, n=4, amp=0.09,
                       color=SOFT_YELLOW, width=3).move_to(hall)
    return VGroup(hall, stack, bolt)


def house_glyph(w: float = 0.72, color=INK_DIM) -> VGroup:
    body = Rectangle(width=w, height=w * 0.62, stroke_color=color, stroke_width=2.2)
    roof = Polygon(body.get_corner(UL) + LEFT * 0.06, body.get_corner(UR) + RIGHT * 0.06,
                   body.get_top() + UP * w * 0.36, stroke_color=color, stroke_width=2.2)
    window = Square(w * 0.2, stroke_color=color, stroke_width=1.6,
                    fill_color=SOFT_YELLOW, fill_opacity=0.0).move_to(body)
    g = VGroup(body, roof, window)
    g.window = window
    return g


def tree_glyph(h: float = 0.9) -> VGroup:
    trunk = Line(ORIGIN, UP * h * 0.25, stroke_color=GRID_DIM, stroke_width=3)
    layers = VGroup(*[
        Polygon(LEFT * (0.3 - 0.07 * i) * h, RIGHT * (0.3 - 0.07 * i) * h,
                UP * 0.28 * h, stroke_color=SAFE_GREEN, stroke_width=2,
                stroke_opacity=0.55).shift(UP * h * (0.22 + 0.2 * i))
        for i in range(3)
    ])
    return VGroup(trunk, layers)


def truck_glyph() -> VGroup:
    bed = Rectangle(width=0.7, height=0.24, stroke_color=INK_DIM, stroke_width=2)
    cab = Rectangle(width=0.24, height=0.2, stroke_color=INK_DIM, stroke_width=2)
    cab.next_to(bed, RIGHT, buff=0).align_to(bed, DOWN)
    w1 = Circle(radius=0.07, stroke_color=INK_DIM, stroke_width=2).move_to(bed.get_corner(DL) + RIGHT * 0.14 + DOWN * 0.02)
    w2 = w1.copy().move_to(cab.get_corner(DR) + LEFT * 0.1 + DOWN * 0.02)
    return VGroup(bed, cab, w1, w2)


def squirrel_glyph() -> VGroup:
    body = Ellipse(width=0.34, height=0.2, stroke_color=INK_DIM, stroke_width=2.2)
    head = Circle(radius=0.075, stroke_color=INK_DIM, stroke_width=2.2)
    head.move_to(body.get_right() + UP * 0.07 + RIGHT * 0.02)
    ear = Polygon(ORIGIN, RIGHT * 0.05, UP * 0.07, stroke_color=INK_DIM,
                  stroke_width=2).move_to(head.get_top() + UP * 0.02)
    tail = ArcBetweenPoints(body.get_left() + UP * 0.02, body.get_left() + UP * 0.34 + LEFT * 0.1,
                            angle=-2.2, stroke_color=INK_DIM, stroke_width=6)
    return VGroup(tail, body, head, ear)


def kite_glyph() -> VGroup:
    d = Polygon(UP * 0.22, RIGHT * 0.15, DOWN * 0.26, LEFT * 0.15,
                stroke_color=ELEC_BLUE, stroke_width=2.2)
    tail = VMobject(stroke_color=ELEC_BLUE, stroke_width=1.6)
    tail.set_points_smoothly([DOWN * 0.26, DOWN * 0.45 + LEFT * 0.12, DOWN * 0.62 + RIGHT * 0.05])
    return VGroup(d, tail)


def padlock_glyph() -> VGroup:
    body = RoundedRectangle(corner_radius=0.04, width=0.3, height=0.24,
                            stroke_color=SOFT_YELLOW, stroke_width=2.5)
    shackle = Arc(radius=0.1, angle=PI, start_angle=0, stroke_color=SOFT_YELLOW,
                  stroke_width=2.5).next_to(body, UP, buff=-0.01)
    return VGroup(body, shackle)


def tag_glyph() -> VGroup:
    card = RoundedRectangle(corner_radius=0.03, width=0.2, height=0.3,
                            stroke_color=DANGER, stroke_width=2.2)
    string = Line(card.get_top(), card.get_top() + UP * 0.12 + LEFT * 0.06,
                  stroke_color=INK_DIM, stroke_width=1.6)
    return VGroup(card, string)


def eye_glyph() -> VGroup:
    top = ArcBetweenPoints(LEFT * 0.22, RIGHT * 0.22, angle=-1.4,
                           stroke_color=INK, stroke_width=2.4)
    bot = ArcBetweenPoints(LEFT * 0.22, RIGHT * 0.22, angle=1.4,
                           stroke_color=INK, stroke_width=2.4)
    pupil = Dot(radius=0.05, color=INK)
    return VGroup(top, bot, pupil)


def lamp_glyph() -> VGroup:
    bulb = Circle(radius=0.14, stroke_color=INK_DIM, stroke_width=2.2,
                  fill_color=SOFT_YELLOW, fill_opacity=0.0)
    base = Rectangle(width=0.12, height=0.08, stroke_color=INK_DIM,
                     stroke_width=2).next_to(bulb, DOWN, buff=0)
    g = VGroup(bulb, base)
    g.bulb = bulb
    return g


def person_glyph(h: float = 0.7) -> VGroup:
    head = Circle(radius=h * 0.11, stroke_color=INK_DIM, stroke_width=2.4)
    body = Line(ORIGIN, DOWN * h * 0.42, stroke_color=INK_DIM, stroke_width=2.4)
    body.next_to(head, DOWN, buff=0.02)
    arms = Line(LEFT * h * 0.16, RIGHT * h * 0.16, stroke_color=INK_DIM,
                stroke_width=2.4).move_to(body.get_top() + DOWN * h * 0.08)
    l1 = Line(body.get_end(), body.get_end() + DOWN * h * 0.3 + LEFT * h * 0.1,
              stroke_color=INK_DIM, stroke_width=2.4)
    l2 = Line(body.get_end(), body.get_end() + DOWN * h * 0.3 + RIGHT * h * 0.1,
              stroke_color=INK_DIM, stroke_width=2.4)
    hat = ArcBetweenPoints(head.get_left(), head.get_right(), angle=-1.8,
                           stroke_color=SOFT_YELLOW, stroke_width=3).shift(UP * h * 0.02)
    return VGroup(head, body, arms, l1, l2, hat)


def stopwatch_glyph() -> VGroup:
    face = Circle(radius=0.26, stroke_color=INK_DIM, stroke_width=2.4)
    stem = Rectangle(width=0.08, height=0.06, stroke_color=INK_DIM,
                     stroke_width=2).next_to(face, UP, buff=0)
    needle = Line(face.get_center(), face.get_center() + UP * 0.2,
                  stroke_color=DANGER, stroke_width=2.6)
    g = VGroup(face, stem, needle)
    g.needle = needle
    return g


def ground_symbol(width: float = 0.42, color=SAFE_GREEN) -> VGroup:
    ls = VGroup(*[Line(LEFT * width * (0.5 - 0.15 * i), RIGHT * width * (0.5 - 0.15 * i),
                       stroke_color=color, stroke_width=3)
                  for i in range(3)])
    ls.arrange(DOWN, buff=0.06)
    return ls


def heat_squiggles(n: int = 3, h: float = 0.4) -> VGroup:
    out = VGroup()
    for i in range(n):
        s = VMobject(stroke_color=DANGER, stroke_width=2.2, stroke_opacity=0.7)
        s.set_points_smoothly([ORIGIN, UP * h * 0.33 + RIGHT * 0.06,
                               UP * h * 0.66 + LEFT * 0.06, UP * h])
        s.shift(RIGHT * 0.18 * i)
        out.add(s)
    return out


# ===========================================================================
# Transmission hardware (S03)
# ===========================================================================


def insulator_string(n: int = 12, disc_rx: float = 0.145, pitch: float = 0.078,
                     color=INK_DIM) -> VGroup:
    """A suspension string hanging DOWN from ORIGIN. `.discs` for per-disc anims."""
    pin = Line(ORIGIN, DOWN * (n * pitch + 0.06), stroke_color=color, stroke_width=2)
    discs = VGroup(*[
        Ellipse(width=2 * disc_rx, height=pitch * 0.62, stroke_color=color,
                stroke_width=1.8, fill_color=BG, fill_opacity=1.0
                ).move_to(DOWN * (pitch * (i + 0.6)))
        for i in range(n)
    ])
    g = VGroup(pin, discs)
    g.discs = discs
    g.end_pt = DOWN * (n * pitch + 0.06)
    return g


def lattice_tower(h: float = 4.4, base_w: float = 1.5, arm_w: float = 3.0,
                  color=STEEL, sw: float = 2.4) -> VGroup:
    """Stylized lattice tower. Exposes `.arm_pts` (3 conductor hangs),
    `.peak_pts` (2 shield-wire tips), `.arm`, `.legs`, `.braces`, `.peaks`."""
    top_w, arm_y = 0.34, 0.76 * h
    legs = VGroup(
        Line(LEFT * base_w / 2, LEFT * top_w / 2 + UP * h, stroke_color=color, stroke_width=sw),
        Line(RIGHT * base_w / 2, RIGHT * top_w / 2 + UP * h, stroke_color=color, stroke_width=sw),
    )

    def w_at(y):
        return base_w / 2 + (top_w / 2 - base_w / 2) * (y / h)

    braces = VGroup()
    n_pan = 5
    for i in range(n_pan):
        y0, y1 = h * i / n_pan, h * (i + 1) / n_pan
        if y1 > arm_y:
            y1 = min(y1, arm_y)
        braces.add(
            Line([-w_at(y0), y0, 0], [w_at(y1), y1, 0], stroke_color=color, stroke_width=sw * 0.62),
            Line([w_at(y0), y0, 0], [-w_at(y1), y1, 0], stroke_color=color, stroke_width=sw * 0.62),
        )
    arm = Line(LEFT * arm_w / 2 + UP * arm_y, RIGHT * arm_w / 2 + UP * arm_y,
               stroke_color=color, stroke_width=sw)
    arm_braces = VGroup(
        Line(LEFT * arm_w / 2 + UP * arm_y, LEFT * w_at(arm_y * 0.9) + UP * arm_y * 0.86,
             stroke_color=color, stroke_width=sw * 0.62),
        Line(RIGHT * arm_w / 2 + UP * arm_y, RIGHT * w_at(arm_y * 0.9) + UP * arm_y * 0.86,
             stroke_color=color, stroke_width=sw * 0.62),
    )
    peak_dx = arm_w * 0.30
    peaks = VGroup(*[
        VGroup(
            Line([s * peak_dx - 0.16, arm_y, 0], [s * peak_dx, h, 0], stroke_color=color, stroke_width=sw * 0.8),
            Line([s * peak_dx + 0.16, arm_y, 0], [s * peak_dx, h, 0], stroke_color=color, stroke_width=sw * 0.8),
        )
        for s in (-1, 1)
    ])
    g = VGroup(legs, braces, arm, arm_braces, peaks)
    g.legs, g.braces, g.arm, g.peaks = legs, braces, arm, peaks
    # invisible markers ride along with every transform of the group,
    # so attachment points stay correct after shift/scale (unlike raw arrays)
    arm_markers = VGroup(*[VectorizedPoint([x, arm_y, 0.0])
                           for x in (-arm_w / 2 + 0.12, 0.0, arm_w / 2 - 0.12)])
    peak_markers = VGroup(*[VectorizedPoint([s * peak_dx, h, 0.0]) for s in (-1, 1)])
    base_markers = VGroup(VectorizedPoint([-base_w / 2, 0, 0]),
                          VectorizedPoint([base_w / 2, 0, 0]))
    g.add(arm_markers, peak_markers, base_markers)
    g.arm_points = lambda: [m.get_center() for m in arm_markers]
    g.peak_points = lambda: [m.get_center() for m in peak_markers]
    g.base_points = lambda: [m.get_center() for m in base_markers]
    return g


def catenary(p1, p2, sag: float = 0.4, color=HV, width: float = 3.0) -> CubicBezier:
    p1, p2 = np.array(p1, float), np.array(p2, float)
    d = (p2 - p1)
    c1 = p1 + d * 0.33 + DOWN * sag * 1.35
    c2 = p1 + d * 0.67 + DOWN * sag * 1.35
    return CubicBezier(p1, c1, c2, p2, stroke_color=color, stroke_width=width)


def lightning_bolt(start, end, seed: int = 3, color=LIGHTNING_Y) -> VGroup:
    core = jagged_line(start, end, seed=seed, n=8, amp=0.35, color=WHITE, width=3.4)
    mid = jagged_line(start, end, seed=seed, n=8, amp=0.35, color=color, width=8.0)
    mid.set_stroke(opacity=0.45)
    outer = jagged_line(start, end, seed=seed, n=8, amp=0.35, color=color, width=16.0)
    outer.set_stroke(opacity=0.15)
    return VGroup(outer, mid, core)


def fence(width: float = 3.0, h: float = 0.9, n: int = 7, color=GRID_DIM) -> VGroup:
    posts = VGroup(*[Line(ORIGIN, UP * h, stroke_color=color, stroke_width=2)
                     .shift(RIGHT * (i * width / (n - 1)))
                     for i in range(n)])
    rail = Line(ORIGIN + UP * h, RIGHT * width + UP * h, stroke_color=color, stroke_width=2)
    rail2 = Line(ORIGIN + UP * h * 0.55, RIGHT * width + UP * h * 0.55,
                 stroke_color=color, stroke_width=1.2)
    g = VGroup(posts, rail, rail2)
    g.move_to(ORIGIN, aligned_edge=DOWN)
    return g


# ===========================================================================
# Substation devices
# ===========================================================================


def post_insulator(h: float = 0.5, color=INK_DIM, n: int = 4) -> VGroup:
    pin = Line(ORIGIN, UP * h, stroke_color=color, stroke_width=2.2)
    sheds = VGroup(*[
        Ellipse(width=min(0.3, h * 0.55), height=0.07, stroke_color=color, stroke_width=1.6,
                fill_color=BG, fill_opacity=1.0).move_to(UP * h * (i + 0.7) / (n + 0.7))
        for i in range(n)
    ])
    g = VGroup(pin, sheds)
    g.top_pt = UP * h
    return g


def arrester(h: float = 1.6, w: float = 0.4) -> VGroup:
    """Surge arrester column. `.housing` (ribbed), `.discs` (MOV stack, starts
    invisible for the cutaway), `.top_pt`, `.gnd_lead`, `.gnd`."""
    col = RoundedRectangle(corner_radius=0.06, width=w * 0.62, height=h,
                           stroke_color=INK_DIM, stroke_width=2.2)
    sheds = VGroup(*[
        Ellipse(width=w, height=0.085, stroke_color=INK_DIM, stroke_width=1.7,
                fill_color=BG, fill_opacity=1.0
                ).move_to(col.get_bottom() + UP * h * (i + 0.75) / 8.6)
        for i in range(8)
    ])
    cap = Line(col.get_top() + LEFT * 0.16, col.get_top() + RIGHT * 0.16,
               stroke_color=INK_DIM, stroke_width=3)
    housing = VGroup(col, sheds, cap)
    discs = hide_stashed(VGroup(*[
        Rectangle(width=w * 0.44, height=h / 9.5, stroke_color=FLUX_PURPLE,
                  stroke_width=1.6, fill_color=FLUX_PURPLE, fill_opacity=0.25
                  ).move_to(col.get_bottom() + UP * h * (i + 0.8) / 7.6)
        for i in range(6)
    ]))
    base = Line(col.get_bottom() + LEFT * 0.2, col.get_bottom() + RIGHT * 0.2,
                stroke_color=INK_DIM, stroke_width=3)
    gnd_lead = VMobject(stroke_color=SAFE_GREEN, stroke_width=2.6)
    gnd_lead.set_points_as_corners([col.get_bottom(), col.get_bottom() + DOWN * 0.32])
    gnd = ground_symbol().next_to(gnd_lead.get_end(), DOWN, buff=0.02)
    top_marker = VectorizedPoint(col.get_top())
    g = VGroup(housing, discs, base, gnd_lead, gnd, top_marker)
    g.housing, g.discs, g.gnd_lead, g.gnd = housing, discs, gnd_lead, gnd
    g.top_pt = col.get_top()          # build-time coordinate (for placement math)
    g.top_point = top_marker.get_center  # live coordinate (after any transform)
    return g


def disconnect(span: float = 2.4, post_h: float = 0.55) -> VGroup:
    """Disconnect switch, side view. `.blade` (a Line hinged at `.hinge_pt`),
    `.jaw_pt`, `.left_pt`, `.right_pt`, `.base`."""
    base = Line(LEFT * span / 2 + LEFT * 0.3, RIGHT * span / 2 + RIGHT * 0.3,
                stroke_color=STEEL, stroke_width=3)
    lp = post_insulator(post_h).shift(LEFT * span / 2)
    rp = post_insulator(post_h).shift(RIGHT * span / 2)
    hinge_pt = lp.top_pt + LEFT * span / 2
    jaw_pt = rp.top_pt + RIGHT * span / 2
    hinge = Dot(hinge_pt, radius=0.05, color=INK)
    jaw = VGroup(
        Line(jaw_pt + LEFT * 0.07 + UP * 0.02, jaw_pt + LEFT * 0.07 + UP * 0.14,
             stroke_color=INK, stroke_width=3),
        Line(jaw_pt + RIGHT * 0.07 + UP * 0.02, jaw_pt + RIGHT * 0.07 + UP * 0.14,
             stroke_color=INK, stroke_width=3),
    )
    blade = Line(hinge_pt, jaw_pt, stroke_color=INK, stroke_width=4.2)
    lead_l = Line(hinge_pt + LEFT * 0.3 + UP * 0.0, hinge_pt, stroke_color=INK_DIM, stroke_width=3)
    lead_r = Line(jaw_pt, jaw_pt + RIGHT * 0.3, stroke_color=INK_DIM, stroke_width=3)
    g = VGroup(base, lp, rp, lead_l, lead_r, jaw, blade, hinge)
    g.blade, g.hinge_pt, g.jaw_pt = blade, hinge_pt, jaw_pt
    g.left_pt, g.right_pt = hinge_pt + LEFT * 0.3, jaw_pt + RIGHT * 0.3
    return g


def breaker_tank(w: float = 2.1, h: float = 0.95) -> VGroup:
    """Dead-tank breaker, cutaway-ready. `.tank`, `.fixed_contact`,
    `.moving_contact` (Line — retract by animating its end), `.spring`,
    `.left_pt`, `.right_pt`, `.internals` (starts invisible), `.gap_center`."""
    tank = RoundedRectangle(corner_radius=0.22, width=w, height=h,
                            stroke_color=STEEL, stroke_width=2.6)
    b1 = post_insulator(0.55).shift(LEFT * w * 0.28 + UP * h / 2)
    b2 = post_insulator(0.55).shift(RIGHT * w * 0.28 + UP * h / 2)
    down1 = Line(LEFT * w * 0.28 + UP * h / 2, LEFT * w * 0.28 + UP * 0.1,
                 stroke_color=INK_DIM, stroke_width=2.6)
    down2 = Line(RIGHT * w * 0.28 + UP * h / 2, RIGHT * w * 0.28 + UP * 0.1,
                 stroke_color=INK_DIM, stroke_width=2.6)
    fixed = Line(LEFT * w * 0.28 + UP * 0.1, LEFT * 0.06 + UP * 0.1,
                 stroke_color=INK, stroke_width=4)
    moving = Line(RIGHT * w * 0.28 + UP * 0.1, LEFT * 0.05 + UP * 0.1,
                  stroke_color=INK, stroke_width=4)
    spring = VMobject(stroke_color=INK_DIM, stroke_width=2)
    zig = [RIGHT * w * 0.30 + UP * 0.1]
    for i in range(6):
        zig.append(RIGHT * (w * 0.30 + 0.05 + 0.05 * i) + UP * (0.1 + (0.06 if i % 2 == 0 else -0.06)))
    spring.set_points_as_corners(zig)
    internals = hide_stashed(VGroup(down1, down2, fixed, moving, spring))
    g = VGroup(tank, b1, b2, internals)
    g.tank, g.internals, g.spring = tank, internals, spring
    g.fixed_contact, g.moving_contact = fixed, moving
    g.left_pt = b1.top_pt + LEFT * w * 0.28 + UP * h / 2
    g.right_pt = b2.top_pt + RIGHT * w * 0.28 + UP * h / 2
    g.gap_center = UP * 0.1
    return g


def ct_ring(r_out: float = 0.46, r_in: float = 0.30) -> VGroup:
    """Window CT around a conductor. `.ring`, `.winding`, `.leads`, `.lead_end`."""
    ring = VGroup(
        Circle(radius=r_out, stroke_color=STEEL, stroke_width=3),
        Circle(radius=r_in, stroke_color=STEEL, stroke_width=2),
    )
    winding = VGroup()
    for k in range(7):
        th = -PI / 2 + (k - 3) * 0.24
        r_mid = (r_out + r_in) / 2
        c = np.array([np.cos(th), np.sin(th), 0]) * r_mid
        winding.add(Circle(radius=(r_out - r_in) * 0.42, stroke_color=COPPER,
                           stroke_width=2).move_to(c))
    lead_end = DOWN * (r_out + 0.55)
    leads = VGroup(
        Line(DOWN * r_out, DOWN * (r_out + 0.55) + LEFT * 0.05, stroke_color=COPPER, stroke_width=2),
        Line(DOWN * r_out, DOWN * (r_out + 0.55) + RIGHT * 0.05, stroke_color=COPPER, stroke_width=2),
    )
    g = VGroup(ring, winding, leads)
    g.ring, g.winding, g.leads, g.lead_end = ring, winding, leads, lead_end
    return g


def bumpy_coil(p1, p2, n: int = 5, r: float = 0.12, color=COPPER,
               width: float = 2.6, side: float = 1.0) -> VMobject:
    """A chain of semicircular bumps from p1 to p2 (schematic winding)."""
    p1, p2 = np.array(p1, float), np.array(p2, float)
    d = p2 - p1
    L = np.linalg.norm(d)
    u = d / L
    perp = np.array([-u[1], u[0], 0]) * side
    pts = []
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        a, b = p1 + d * t0, p1 + d * t1
        mid = (a + b) / 2 + perp * r
        pts += [a, mid]
    pts.append(p2)
    v = VMobject(stroke_color=color, stroke_width=width)
    v.set_points_smoothly(pts)
    return v


def pt_unit(h: float = 1.1) -> VGroup:
    """Potential/voltage transformer tap. `.coil`, `.top_pt`, `.sec`, `.dial_pt`."""
    top = ORIGIN
    coil = bumpy_coil(top + DOWN * 0.15, top + DOWN * (0.15 + h * 0.55), n=5, r=0.11)
    core1 = Line(coil.get_center() + RIGHT * 0.16 + UP * 0.3,
                 coil.get_center() + RIGHT * 0.16 + DOWN * 0.3,
                 stroke_color=STEEL, stroke_width=2.4)
    core2 = core1.copy().shift(RIGHT * 0.05)
    sec = bumpy_coil(core1.get_top() + RIGHT * 0.21, core1.get_bottom() + RIGHT * 0.21,
                     n=3, r=0.08, side=-1.0)
    drop = Line(top, top + DOWN * 0.15, stroke_color=INK_DIM, stroke_width=2.4)
    gnd_lead = Line(coil.get_end(), coil.get_end() + DOWN * 0.2, stroke_color=SAFE_GREEN,
                    stroke_width=2.2)
    gnd = ground_symbol(0.3).next_to(gnd_lead.get_end(), DOWN, buff=0.02)
    g = VGroup(drop, coil, core1, core2, sec, gnd_lead, gnd)
    g.coil, g.sec = coil, sec
    g.top_pt = top
    g.dial_pt = sec.get_center() + RIGHT * 0.5
    return g


def capacitor_stack(n: int = 3) -> VGroup:
    g = VGroup()
    for i in range(n):
        y = -i * 0.22
        g.add(Line(LEFT * 0.14 + UP * y, RIGHT * 0.14 + UP * y, stroke_color=INK_DIM, stroke_width=2.6),
              Line(LEFT * 0.14 + UP * (y - 0.07), RIGHT * 0.14 + UP * (y - 0.07),
                   stroke_color=INK_DIM, stroke_width=2.6))
        if i < n - 1:
            g.add(Line(UP * (y - 0.07), UP * (y - 0.22), stroke_color=INK_DIM, stroke_width=1.8))
    return g


def meter_dial(letter: str, r: float = 0.3, color=ELEC_BLUE) -> VGroup:
    face = Circle(radius=r, stroke_color=color, stroke_width=2.6)
    ticks = VGroup(*[
        Line(face.point_at_angle(a), face.point_at_angle(a) * (1 - 0.12 / r) if False else
             face.point_at_angle(a) + (face.get_center() - face.point_at_angle(a)) * 0.14,
             stroke_color=color, stroke_width=1.8)
        for a in (2.2, PI / 2, 0.9)
    ])
    needle = Line(face.get_center(), face.get_center() + r * 0.72 * np.array([np.cos(2.0), np.sin(2.0), 0]),
                  stroke_color=INK, stroke_width=2.6)
    txt = Text(letter, font_size=20, color=color).move_to(face.get_center() + DOWN * r * 0.45)
    g = VGroup(face, ticks, needle, txt)
    g.needle, g.face = needle, face
    return g


def relay_box(w: float = 0.95, h: float = 0.6) -> VGroup:
    box = RoundedRectangle(corner_radius=0.08, width=w, height=h,
                           stroke_color=ELEC_BLUE, stroke_width=2.6)
    z = jagged_line(LEFT * w * 0.26, RIGHT * w * 0.26, seed=11, n=5, amp=0.1,
                    color=ELEC_BLUE, width=2.4).move_to(box)
    g = VGroup(box, z)
    g.box = box
    return g


# ===========================================================================
# Power transformer (S08)
# ===========================================================================


def radiator_fins(h: float = 1.5, n: int = 6, gap: float = 0.14) -> VGroup:
    fins = VGroup(*[Line(UP * h / 2, DOWN * h / 2, stroke_color=STEEL, stroke_width=2.2)
                    .shift(RIGHT * i * gap) for i in range(n)])
    top = Line(fins[0].get_start(), fins[-1].get_start(), stroke_color=STEEL, stroke_width=2.6)
    bot = Line(fins[0].get_end(), fins[-1].get_end(), stroke_color=STEEL, stroke_width=2.6)
    g = VGroup(fins, top, bot)
    g.move_to(ORIGIN)
    return g


def power_transformer(w: float = 3.6, h: float = 2.3) -> VGroup:
    """The star of S08. Exposes `.tank .oil .core .core_path .hv_coil .lv_coil
    .hv_bushings .lv_bushings .fins .hv_top_pts .lv_top_pts`."""
    tank = RoundedRectangle(corner_radius=0.16, width=w, height=h,
                            stroke_color=STEEL, stroke_width=3)
    oil = RoundedRectangle(corner_radius=0.16, width=w - 0.08, height=h - 0.08,
                           stroke_width=0, fill_color=OIL_BLUE, fill_opacity=0.0)
    hv_bushings = VGroup(*[
        post_insulator(0.85, n=5).shift(LEFT * w * (0.36 - 0.11 * i) + UP * h / 2)
        for i in range(3)
    ])
    lv_bushings = VGroup(*[
        post_insulator(0.42, n=3).shift(RIGHT * w * (0.36 - 0.11 * i) + UP * h / 2)
        for i in range(3)
    ])
    # core: closed rectangular loop (two limbs), drawn as outer+inner outline
    cw, ch = w * 0.52, h * 0.66
    outer = RoundedRectangle(corner_radius=0.1, width=cw, height=ch,
                             stroke_color=STEEL, stroke_width=2.6)
    inner = RoundedRectangle(corner_radius=0.06, width=cw - 0.56, height=ch - 0.56,
                             stroke_color=STEEL, stroke_width=2.6)
    core = VGroup(outer, inner).shift(DOWN * h * 0.08)
    core_path = RoundedRectangle(corner_radius=0.08, width=cw - 0.28, height=ch - 0.28
                                 ).move_to(core).set_stroke(opacity=0)
    # windings: stacked flat loops around left / right limbs
    limb_x = (cw - 0.28) / 2

    def coil_stack(x, n, color, ry=0.075, rx=0.30):
        return VGroup(*[
            Ellipse(width=2 * rx, height=2 * ry, stroke_color=color, stroke_width=2.4,
                    ).move_to(core.get_center() + RIGHT * x +
                              UP * ((i - (n - 1) / 2) * (ch - 0.75) / n))
            for i in range(n)
        ])

    hv_coil = coil_stack(-limb_x, 9, HV)
    lv_coil = coil_stack(limb_x, 4, LV, ry=0.11, rx=0.26)
    # core_path lives inside the group (invisible) so it follows transforms
    internals = hide_stashed(VGroup(core, hv_coil, lv_coil, core_path))
    fins = radiator_fins(h * 0.62, n=6).next_to(tank, RIGHT, buff=0.18)
    pipes = VGroup(
        Line(tank.get_right() + UP * h * 0.28, fins.get_corner(UL) + DOWN * 0.02,
             stroke_color=STEEL, stroke_width=2.4),
        Line(tank.get_right() + DOWN * h * 0.28, fins.get_corner(DL) + UP * 0.02,
             stroke_color=STEEL, stroke_width=2.4),
    )
    g = VGroup(oil, tank, hv_bushings, lv_bushings, internals, fins, pipes)
    g.tank, g.oil, g.core, g.core_path = tank, oil, core, core_path
    g.hv_coil, g.lv_coil = hv_coil, lv_coil
    g.hv_bushings, g.lv_bushings, g.fins, g.internals = hv_bushings, lv_bushings, fins, internals
    g.hv_top_pts = [b.top_pt + b.get_bottom() for b in hv_bushings]
    g.lv_top_pts = [b.top_pt + b.get_bottom() for b in lv_bushings]
    return g


# ===========================================================================
# Distribution hardware (S09, S11)
# ===========================================================================


def utility_pole(h: float = 2.0, arm: float = 0.9) -> VGroup:
    pole = Line(ORIGIN, UP * h, stroke_color=STEEL, stroke_width=3)
    xarm = Line(LEFT * arm / 2 + UP * h * 0.88, RIGHT * arm / 2 + UP * h * 0.88,
                stroke_color=STEEL, stroke_width=2.6)
    pins = VGroup(*[Line(UP * h * 0.88 + RIGHT * x, UP * h * 0.88 + RIGHT * x + UP * 0.1,
                         stroke_color=INK_DIM, stroke_width=2)
                    for x in (-arm / 2 + 0.08, 0, arm / 2 - 0.08)])
    g = VGroup(pole, xarm, pins)
    g.top_pt = UP * h * 0.88 + UP * 0.1
    g.arm_y = h * 0.88 + 0.1
    return g


def recloser() -> VGroup:
    tank = RoundedRectangle(corner_radius=0.09, width=0.62, height=0.78,
                            stroke_color=INK, stroke_width=2.6)
    b1 = post_insulator(0.28, n=2).shift(LEFT * 0.16 + UP * 0.39)
    b2 = post_insulator(0.28, n=2).shift(RIGHT * 0.16 + UP * 0.39)
    r = T("R", font_size=26, color=INK).move_to(tank)
    g = VGroup(tank, b1, b2, r)
    g.tank = tank
    g.left_pt = b1.top_pt + LEFT * 0.16 + UP * 0.39
    g.right_pt = b2.top_pt + RIGHT * 0.16 + UP * 0.39
    return g


def fused_cutout(tube_l: float = 0.78) -> VGroup:
    """Fused cutout: tube hinged at bottom. Closed = tilted up-right ~20° from
    vertical. `.tube` (rotate about `.hinge_pt` to open), `.element`, `.mount`."""
    mount = post_insulator(0.4, n=3)
    hinge_pt = mount.top_pt + DOWN * 0.02 + RIGHT * 0.18
    ang = 70 * DEGREES  # from horizontal
    tip = hinge_pt + tube_l * np.array([np.cos(ang), np.sin(ang), 0])
    tube = RoundedRectangle(corner_radius=0.045, width=0.11, height=tube_l,
                            stroke_color=INK, stroke_width=2.4)
    tube.rotate(-(PI / 2 - ang)).move_to((hinge_pt + tip) / 2)
    element = Line(hinge_pt + (tip - hinge_pt) * 0.12, hinge_pt + (tip - hinge_pt) * 0.88,
                   stroke_color=INK_DIM, stroke_width=2)
    tube_grp = VGroup(tube, element)
    hinge = Dot(hinge_pt, radius=0.045, color=INK)
    g = VGroup(mount, hinge, tube_grp)
    g.tube, g.element, g.hinge_pt, g.tip_pt = tube_grp, element, hinge_pt, tip
    return g


def can_transformer() -> VGroup:
    """The pole-top distribution can teased in S11."""
    can = RoundedRectangle(corner_radius=0.1, width=0.5, height=0.62,
                           stroke_color=STEEL, stroke_width=2.6)
    b = post_insulator(0.22, n=2).shift(UP * 0.31 + LEFT * 0.1)
    g = VGroup(can, b)
    g.can = can
    return g


# ===========================================================================
# Single-line diagram symbols + the shared journey layout (S02 & S10)
# ===========================================================================


def sld_source(r: float = 0.34) -> VGroup:
    c = Circle(radius=r, stroke_color=INK, stroke_width=2.6)
    t = MathTex(r"\mathrm{G}\!\sim", font_size=30, color=INK).move_to(c)
    g = VGroup(c, t)
    g.circle = c
    return g


def sld_breaker(side: float = 0.34, color=INK) -> VGroup:
    g = VGroup(Square(side, stroke_color=color, stroke_width=2.6, fill_color=BG, fill_opacity=1))
    return g


def sld_recloser(side: float = 0.34) -> VGroup:
    sq = Square(side, stroke_color=INK, stroke_width=2.6, fill_color=BG, fill_opacity=1)
    t = T("R", font_size=18, color=INK).move_to(sq)
    return VGroup(sq, t)


def sld_disconnect(gap: float = 0.42) -> VGroup:
    """In-line gap with a slanted blade, IEEE-ish."""
    hinge = Dot(LEFT * gap / 2, radius=0.04, color=INK)
    blade = Line(LEFT * gap / 2, RIGHT * gap / 2 + UP * 0.22, stroke_color=INK, stroke_width=2.6)
    g = VGroup(hinge, blade)
    g.blade = blade
    return g


def sld_transformer(r: float = 0.3) -> VGroup:
    c1 = Circle(radius=r, stroke_color=HV, stroke_width=2.8).shift(LEFT * r * 0.62)
    c2 = Circle(radius=r, stroke_color=LV, stroke_width=2.8).shift(RIGHT * r * 0.62)
    g = VGroup(c1, c2)
    g.hv_circle, g.lv_circle = c1, c2
    return g


def sld_arrester() -> VGroup:
    drop = Line(ORIGIN, DOWN * 0.22, stroke_color=INK_DIM, stroke_width=2.2)
    block = Rectangle(width=0.16, height=0.3, stroke_color=INK, stroke_width=2.2)
    block.next_to(drop, DOWN, buff=0)
    arrow = Arrow(block.get_top() + UP * 0.06, block.get_bottom() + DOWN * 0.02,
                  stroke_width=2, tip_length=0.1, color=INK, buff=0)
    lead = Line(block.get_bottom(), block.get_bottom() + DOWN * 0.14,
                stroke_color=SAFE_GREEN, stroke_width=2.2)
    gnd = ground_symbol(0.26).next_to(lead.get_end(), DOWN, buff=0.02)
    return VGroup(drop, block, arrow, lead, gnd)


def sld_ct(r: float = 0.15) -> VGroup:
    return VGroup(Circle(radius=r, stroke_color=ELEC_BLUE, stroke_width=2.4))


def sld_pt() -> VGroup:
    drop = Line(ORIGIN, DOWN * 0.18, stroke_color=INK_DIM, stroke_width=2)
    c1 = Circle(radius=0.11, stroke_color=ELEC_BLUE, stroke_width=2.2).next_to(drop, DOWN, buff=0)
    c2 = Circle(radius=0.11, stroke_color=ELEC_BLUE, stroke_width=2.2
                ).move_to(c1.get_center() + DOWN * 0.15)
    return VGroup(drop, c1, c2)


def sld_fuse(w: float = 0.4, h: float = 0.16) -> VGroup:
    box = Rectangle(width=w, height=h, stroke_color=INK, stroke_width=2.4)
    line = Line(LEFT * w / 2, RIGHT * w / 2, stroke_color=INK, stroke_width=2.4)
    return VGroup(box, line)


def tower_tick(h: float = 0.42) -> VGroup:
    """Tiny lattice-mast tick decorating line sections of the diagram."""
    l1 = Line(DOWN * h / 2 + LEFT * 0.09, UP * h / 2, stroke_color=STEEL, stroke_width=1.8)
    l2 = Line(DOWN * h / 2 + RIGHT * 0.09, UP * h / 2, stroke_color=STEEL, stroke_width=1.8)
    l3 = Line(LEFT * 0.14, RIGHT * 0.14, stroke_color=STEEL, stroke_width=1.8).shift(UP * h * 0.18)
    return VGroup(l1, l2, l3)


class SingleLine:
    """The journey's single-line diagram — one layout, two render modes, so the
    S02 roadmap and the S10 recap match exactly.

    `build("silhouette")` → dim ghost boxes where the devices will be.
    `build("full")`       → real IEEE-ish symbols.

    Attributes after build(): `.group`, `.hv_path`, `.lv_path`, `.devices`
    (name → mobject), `.bus_y`.
    """

    X = {
        "src": -6.15, "tower1": -4.95, "tower2": -3.95,
        "arrester": -3.0, "disconnect": -2.2, "breaker": -1.35,
        "ct": -0.7, "pt": -0.25, "xfmr": 0.75,
        "recloser": 2.35, "pole": 3.3, "fuse": 4.15, "house": 5.85,
    }
    FENCE = (-3.45, 1.45)

    def __init__(self, bus_y: float = 0.0):
        self.bus_y = bus_y
        self.devices: dict[str, VGroup] = {}
        self.group = VGroup()
        self.hv_path: VMobject | None = None
        self.lv_path: VMobject | None = None

    def _at(self, name: str, dy: float = 0.0):
        return np.array([self.X[name], self.bus_y + dy, 0.0])

    def build(self, mode: str = "full") -> VGroup:
        y = self.bus_y
        g = VGroup()
        dev = self.devices

        src = sld_source().move_to(self._at("src"))
        dev["src"] = src

        house = house_glyph().move_to(self._at("house", 0.12))
        dev["house"] = house
        house_in = np.array([house.get_left()[0] - 0.06, y, 0])

        # transformer node: real symbol in full mode, ghost box in silhouette
        if mode == "silhouette":
            xf = RoundedRectangle(corner_radius=0.08, width=0.62, height=0.7,
                                  stroke_color=INK_DIM, stroke_width=1.8,
                                  stroke_opacity=0.4).move_to(self._at("xfmr"))
            dev["ghost_xfmr"] = xf
            xf_left, xf_right = xf.get_left(), xf.get_right()
        else:
            xf = sld_transformer().move_to(self._at("xfmr"))
            dev["xfmr"] = xf
            xf_left = np.array([xf.hv_circle.get_left()[0], y, 0])
            xf_right = np.array([xf.lv_circle.get_right()[0], y, 0])

        # bus lines (always live coordinates, always at bus height)
        src_out = np.array([src.circle.get_right()[0], y, 0])
        hv_bus = Line(src_out, xf_left, stroke_color=HV, stroke_width=3.2)
        lv_bus = Line(xf_right, house_in, stroke_color=LV, stroke_width=3.2)
        dev["hv_bus"], dev["lv_bus"] = hv_bus, lv_bus
        g.add(hv_bus, lv_bus, src, xf, house)
        self.hv_path = Line(src_out, xf_left)
        self.lv_path = Line(xf_right, house_in)

        # decorative masts / poles
        t1 = tower_tick().move_to(self._at("tower1", 0.19))
        t2 = tower_tick().move_to(self._at("tower2", 0.19))
        pole = tower_tick(0.34).move_to(self._at("pole", 0.15))
        dev["towers"] = VGroup(t1, t2)
        dev["pole"] = pole
        g.add(t1, t2, pole)

        # substation fence zone
        x0, x1 = self.FENCE
        fence_box = RoundedRectangle(
            corner_radius=0.12, width=x1 - x0, height=2.6,
            stroke_color=GRID_DIM, stroke_width=1.8,
        ).move_to(np.array([(x0 + x1) / 2, y - 0.35, 0]))
        fence_label = T("SUBSTATION", font_size=15, color=INK_DIM).set_opacity(0.75)
        fence_label.next_to(fence_box, UP, buff=0.07).align_to(fence_box, LEFT).shift(RIGHT * 0.12)
        dev["fence"] = VGroup(fence_box, fence_label)
        g.add(dev["fence"])

        if mode == "silhouette":
            for name in ("arrester", "disconnect", "breaker", "sensors"):
                x = (self.X["ct"] + self.X["pt"]) / 2 if name == "sensors" else self.X[name]
                ghost = RoundedRectangle(corner_radius=0.08, width=0.55, height=0.7,
                                         stroke_color=INK_DIM, stroke_width=1.8,
                                         stroke_opacity=0.4)
                ghost.move_to(np.array([x, y, 0]))
                dev[f"ghost_{name}"] = ghost
                g.add(ghost)
            self.group = g
            return g

        arr = sld_arrester()
        arr.shift(self._at("arrester") - arr[0].get_start())
        dev["arrester"] = arr

        dis = sld_disconnect().move_to(self._at("disconnect", 0.06))
        dev["disconnect"] = dis
        brk = sld_breaker().move_to(self._at("breaker"))
        dev["breaker"] = brk
        ct = sld_ct().move_to(self._at("ct"))
        dev["ct"] = ct
        pt = sld_pt()
        pt.shift(self._at("pt") - pt[0].get_start())
        dev["pt"] = pt
        rec = sld_recloser().move_to(self._at("recloser"))
        dev["recloser"] = rec
        fuse = sld_fuse().move_to(self._at("fuse"))
        dev["fuse"] = fuse

        relay = relay_box(0.8, 0.5).move_to(np.array([self.X["ct"] + 0.25, y - 1.35, 0]))
        dev["relay"] = relay
        s1 = DashedLine(ct.get_bottom(), relay.box.get_corner(UL) + RIGHT * 0.1,
                        stroke_color=ELEC_BLUE, stroke_width=1.6, dash_length=0.07)
        s2 = DashedLine(pt[-1].get_bottom(), relay.box.get_top(),
                        stroke_color=ELEC_BLUE, stroke_width=1.6, dash_length=0.07)
        trip = DashedLine(relay.box.get_left(), brk.get_bottom() + DOWN * 0.05,
                          stroke_color=DANGER, stroke_width=1.6, dash_length=0.07)
        dev["signals"] = VGroup(s1, s2, trip)

        g.add(arr, dis, brk, ct, pt, rec, fuse, relay, dev["signals"])
        self.group = g
        return g


# ===========================================================================
# Misc scene furniture
# ===========================================================================


def state_chip(text: str, color=INK_DIM) -> VGroup:
    t = Text(text, font_size=19, color=color)
    box = RoundedRectangle(corner_radius=0.07, width=t.width + 0.24, height=t.height + 0.2,
                           stroke_color=color, stroke_width=1.8,
                           fill_color=BG, fill_opacity=0.9).move_to(t)
    return VGroup(box, t)


def scope_panel(w: float = 5.6, h: float = 2.4) -> VGroup:
    """A minimal oscilloscope frame with a zero axis. `.zero_y`, `.x0`, `.x1`."""
    frame = RoundedRectangle(corner_radius=0.12, width=w, height=h,
                             stroke_color=GRID_DIM, stroke_width=2)
    axis = Line(LEFT * (w / 2 - 0.2), RIGHT * (w / 2 - 0.2), stroke_color=GRID_DIM,
                stroke_width=1.4)
    g = VGroup(frame, axis)
    g.frame, g.axis = frame, axis
    g.zero_y = 0.0
    g.x0, g.x1 = -w / 2 + 0.25, w / 2 - 0.25
    return g

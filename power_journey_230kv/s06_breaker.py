"""S06 · Circuit Breaker — clearing the fault (5:10–6:40).
Scene t = video t − 310 s.

A fault explodes the current; relay detects in one cycle; the breaker parts
its contacts and kills the arc at a natural current zero.

Layout: bus on top; scope center-left with the cycle ruler under it;
protection chain (CT → relay → breaker) on the right; the dielectric-race
graph bottom-center-right.

    manim render -qh s06_breaker.py CircuitBreakerScene
"""

from manim import *

from pj_style import *
from pj_assets import (DotFlow, breaker_tank, ct_ring, relay_box, scope_panel)

DUR = 90.0
BUS_Y = 3.1

# ---- the fault-current story, in cycles (scope x-unit = 1 cycle) -----------
X_FAULT = 3.0    # branch touches the phase
X_TRIP = 4.0     # relay orders the trip (1 cycle to detect)
X_PART = 4.6     # contacts fly apart — arcing starts
X_CLEAR = 6.5    # arc dies at this current zero
X_END = 10.0
PHI = PI / 2     # worst-case asymmetry


def i_of(x: float) -> float:
    """Current waveform in scope units: load → fault (offset) → cleared."""
    if x < X_FAULT:
        return 0.24 * np.sin(TAU * x)
    if x < X_CLEAR:
        dx = x - X_FAULT
        return 0.92 * (np.sin(TAU * x + PHI) - np.exp(-dx / 1.1) * np.sin(PHI))
    return 0.0


class CircuitBreakerScene(PJScene):
    def construct(self):
        # ------------------------------------------------ shot 1 · [5:10]
        bus = Line(LEFT * 7.4 + UP * BUS_Y, RIGHT * 7.4 + UP * BUS_Y,
                   stroke_color=HV, stroke_width=3.2)
        flow = DotFlow(Line(LEFT * 7.4 + UP * BUS_Y, RIGHT * 7.4 + UP * BUS_Y),
                       n=10, rate=0.1, color=HV, radius=0.042)
        self.add(bus, flow)

        branch = VMobject(stroke_color=ManimColor("#8a6a4f"), stroke_width=4)
        branch.set_points_smoothly([[-4.4, BUS_Y + 2.6, 0], [-4.8, BUS_Y + 1.7, 0],
                                    [-4.6, BUS_Y + 0.9, 0], [-4.95, BUS_Y + 0.15, 0]])
        twig = Line([-4.7, BUS_Y + 1.25, 0], [-4.15, BUS_Y + 0.9, 0],
                    stroke_color=ManimColor("#8a6a4f"), stroke_width=3)
        tree = VGroup(branch, twig)
        fault_pt = np.array([-4.95, BUS_Y + 0.05, 0])
        self.play(tree.animate.shift(DOWN * 0.55), run_time=1.8, rate_func=rush_into)
        ftick = FrameTick()
        fault_arc = always_redraw(lambda: electric_arc(
            fault_pt + DOWN * 0.45, tree.get_bottom() + DOWN * 0.02, seed=ftick()))
        self.add(fault_arc)
        ftag = chip("FAULT", DANGER, 22).move_to([-6.2, BUS_Y - 0.75, 0])
        q = q_chip("then what does the stopping?")
        q.to_corner(DL, buff=0.55)
        self.play(Flash(fault_pt, color=LIGHTNING_Y, flash_radius=0.6, num_lines=12),
                  FadeIn(ftag, scale=1.3), run_time=0.8)
        self.play(Write(q[0], run_time=1.0), Create(q[1], run_time=0.6))

        # ------------------------------------------------ shot 2 · [5:21]
        self.sync(11)
        scope = scope_panel(w=7.0, h=2.8).move_to([-2.9, 0.75, 0])
        cx = scope.get_center()
        CYC_W = 0.63
        x_left = cx[0] + scope.x0

        def to_scene(x_cyc: float) -> float:
            return x_left + x_cyc * CYC_W

        xr = ValueTracker(0.0)  # how many cycles of the story are drawn

        def trace_fn():
            xs = np.linspace(0, max(xr.get_value(), 0.02), 300)
            pts = [np.array([to_scene(x), cx[1] + i_of(x), 0]) for x in xs]
            v = VMobject(stroke_color=HV, stroke_width=3.0)
            v.set_points_as_corners(pts)
            return v

        trace = always_redraw(trace_fn)
        self.play(Create(scope.frame), Create(scope.axis), run_time=0.9)
        self.add(trace)
        self.play(xr.animate.set_value(X_FAULT), run_time=2.2, rate_func=linear)
        load_t = label("load: 400 A", 19).move_to([to_scene(1.4), cx[1] + 0.62, 0])
        self.play(FadeIn(load_t), run_time=0.6)
        self.play(xr.animate.set_value(X_TRIP), run_time=1.6, rate_func=linear)
        fault_t = label("fault: 15,000 A", 20, DANGER)
        fault_t.move_to([to_scene(5.6), cx[1] + 1.62, 0])
        heat = eq(r"\text{heat} \propto I^2 t", size=30, color=DANGER)
        heat.move_to([5.7, -0.5, 0])
        thermo_bg = Rectangle(width=0.3, height=1.5, stroke_color=INK_DIM,
                              stroke_width=2).next_to(heat, DOWN, buff=0.3)
        thermo = Rectangle(width=0.3, height=0.02, stroke_width=0, fill_color=DANGER,
                           fill_opacity=0.9)
        thermo.add_updater(lambda m: m.stretch_to_fit_height(
            max(0.02, min(1.46, 0.5 * (xr.get_value() - X_FAULT)))
        ).move_to(thermo_bg.get_bottom() + UP * (0.02 + m.height / 2)))
        self.play(FadeIn(fault_t), Write(heat), FadeIn(thermo_bg), run_time=1.0)
        self.add(thermo)

        # ------------------------------------------------ shot 3 · [5:37]
        self.sync(27)
        ring = ct_ring(0.34, 0.22).move_to([0.9, BUS_Y, 0])
        ring_tag = label("sensor (next segment)", 17).move_to([0.9, BUS_Y - 0.75, 0])
        relay = relay_box().move_to([2.75, 1.55, 0])
        relay_t = label("relay — the brain", 19, ELEC_BLUE).next_to(relay, UP, buff=0.14)
        s1 = DashedLine(ring.get_bottom(), relay.box.get_corner(UL) + RIGHT * 0.12,
                        stroke_color=ELEC_BLUE, stroke_width=1.8, dash_length=0.08)
        brk = breaker_tank(w=2.3, h=1.05)
        brk.shift(np.array([5.15, BUS_Y, 0]) - (brk.left_pt + brk.right_pt) / 2)
        trip_path = VMobject().set_points_as_corners(
            [relay.box.get_right(), [5.15, 1.55, 0], [5.15, brk.tank.get_bottom()[1], 0]])
        trip_line = DashedVMobject(trip_path, num_dashes=22).set_stroke(DANGER, 1.8)

        ruler_y = -1.15
        ruler = VGroup(Line([to_scene(0), ruler_y, 0], [to_scene(10), ruler_y, 0],
                            stroke_color=INK_DIM, stroke_width=1.8))
        for k in range(0, 11):
            tick_h = 0.13 if k % 5 else 0.2
            ruler.add(Line([to_scene(k), ruler_y, 0], [to_scene(k), ruler_y - tick_h, 0],
                           stroke_color=INK_DIM, stroke_width=1.8))
        rl = label("cycles at 60 Hz", 17).next_to(ruler, DOWN, buff=0.12).align_to(ruler, LEFT)

        self.play(FadeIn(ring), FadeIn(ring_tag), FadeIn(relay), FadeIn(relay_t),
                  Create(s1), FadeIn(brk), Create(ruler), FadeIn(rl), run_time=2.2)

        detect = chip("t = 1 cycle: detect", ELEC_BLUE, 19).move_to([2.75, 0.8, 0])
        self.play(Indicate(relay, color=ELEC_BLUE), FadeIn(detect, shift=UP * 0.1),
                  run_time=1.0)
        pulse = Dot(radius=0.07, color=DANGER).move_to(trip_path.get_start())
        self.add(trip_line)
        self.play(MoveAlongPath(pulse, trip_path), run_time=0.9, rate_func=linear)
        self.remove(pulse)

        # ------------------------------------------------ shot 4 · [5:51]
        self.sync(41)
        self.play(brk.tank.animate.set_stroke(opacity=0.25),
                  reveal(brk.internals, run_time=1.0))
        moving = brk.moving_contact
        tip_to = moving.get_start() + LEFT * 0.25
        gap_arc_on = [True]
        atick = FrameTick()

        def mk_arc():
            if not gap_arc_on[0]:
                return VGroup()
            return electric_arc(brk.fixed_contact.get_end(), moving.get_end(),
                                seed=atick())
        gap_arc = always_redraw(mk_arc)
        self.play(xr.animate.set_value(X_PART), run_time=0.7, rate_func=linear)
        self.add(gap_arc)
        self.play(moving.animate.put_start_and_end_on(moving.get_start(), tip_to),
                  Flash(brk.spring.get_center(), color=INK, flash_radius=0.3),
                  run_time=0.5, rate_func=rush_into)
        cont = label("contacts open — current continues", 19, DANGER)
        cont.move_to([4.7, 0.42, 0])
        self.play(FadeIn(cont), xr.animate.set_value(5.35), run_time=1.6,
                  rate_func=linear)

        # ------------------------------------------------ shot 5 · [6:04] slow-mo
        self.sync(54)
        slow = chip("slow motion ×100", SOFT_YELLOW, 22)
        slow.move_to([-2.9, 2.55, 0])
        self.play(FadeIn(slow, scale=0.9), FadeOut(ftag), FadeOut(load_t),
                  FadeOut(fault_t), FadeOut(ring_tag), FadeOut(detect), run_time=0.8)
        # crawl toward the current zero at x = 6.0 …
        self.play(xr.animate.set_value(5.97), run_time=2.6, rate_func=linear)
        zero_pt = np.array([to_scene(6.0), cx[1], 0])
        zmark = Circle(radius=0.15, stroke_color=SOFT_YELLOW, stroke_width=2.4
                       ).move_to(zero_pt)
        z_t = label("current zero — 120 every second", 18, SOFT_YELLOW)
        z_t.move_to([-2.4, cx[1] - 1.12, 0])
        self.play(Create(zmark), FadeIn(z_t), xr.animate.set_value(6.02),
                  run_time=1.6)

        # the race: gap strength (green) vs returning voltage (orange)
        r_o = np.array([1.35, -3.05, 0])
        rx = Arrow(r_o, r_o + RIGHT * 2.7, buff=0, stroke_width=2, tip_length=0.13,
                   color=INK_DIM)
        ry = Arrow(r_o, r_o + UP * 1.5, buff=0, stroke_width=2, tip_length=0.13,
                   color=INK_DIM)
        gap_curve = ParametricFunction(
            lambda t: r_o + RIGHT * 2.4 * t + UP * 1.25 * (1 - np.exp(-4 * t)),
            t_range=[0, 1], stroke_color=SAFE_GREEN, stroke_width=3)
        rec_curve = ParametricFunction(
            lambda t: r_o + RIGHT * 2.4 * t +
            UP * np.clip(0.7 * t * (1 + 0.45 * np.sin(TAU * 2.2 * t)), 0, 1.4),
            t_range=[0, 1], stroke_color=HV, stroke_width=3)
        g_t = label("gap strength", 17, SAFE_GREEN)
        g_t.next_to(gap_curve.get_end(), UP, buff=0.08).shift(LEFT * 0.3)
        r_t = label("returning voltage", 17, HV)
        r_t.next_to(rec_curve.get_end(), DOWN, buff=0.1).shift(LEFT * 0.35)
        # SF6 / vacuum floods the gap
        gap_fill = VGroup(*[
            Line(moving.get_end() + UP * 0.12 + LEFT * 0.07 * k + RIGHT * 0.04,
                 brk.fixed_contact.get_end() + DOWN * 0.12 + LEFT * 0.07 * k,
                 stroke_color=ELEC_BLUE, stroke_width=1.4, stroke_opacity=0.7)
            for k in range(3)
        ])
        quench = label("vacuum / SF₆ floods the gap", 18, ELEC_BLUE)
        quench.move_to([4.85, 0.85, 0])
        gap_arc_on[0] = False
        self.play(FadeIn(gap_fill), FadeOut(cont), FadeIn(quench),
                  GrowArrow(rx), GrowArrow(ry), run_time=1.0)
        self.play(Create(gap_curve), Create(rec_curve), run_time=2.6)
        self.play(FadeIn(g_t), FadeIn(r_t), run_time=0.7)
        win = VGroup(tick(), label("arc cannot restrike", 19, SAFE_GREEN))
        win.arrange(RIGHT, buff=0.15).next_to(rx, DOWN, buff=0.28).align_to(rx, LEFT)
        self.play(FadeIn(win, shift=UP * 0.1), run_time=0.8)
        self.wait(1.2)

        # time resnaps: the story finishes at speed
        self.play(FadeOut(slow), FadeOut(zmark), FadeOut(z_t),
                  xr.animate.set_value(X_END),
                  FadeOut(fault_arc, run_time=0.4), run_time=1.4, rate_func=linear)
        self.remove(fault_arc)

        # ------------------------------------------------ shot 6 · [6:27]
        self.sync(77)
        brace = BraceBetweenPoints([to_scene(X_FAULT), ruler_y - 0.32, 0],
                                   [to_scene(X_CLEAR + 0.5), ruler_y - 0.32, 0],
                                   direction=DOWN, color=SOFT_YELLOW)
        btxt = label("fault → cleared: 3–5 cycles   (< 0.1 s)", 20, SOFT_YELLOW)
        btxt.next_to(brace, DOWN, buff=0.12)
        dead = Line([6.3, BUS_Y, 0], [7.4, BUS_Y, 0], stroke_color=GRID_DIM,
                    stroke_width=3.4)
        self.play(FadeIn(brace), FadeIn(btxt), FadeOut(rl), run_time=1.0)
        self.play(FadeIn(dead), flow.animate.set_opacity(0),
                  tree.animate.shift(DOWN * 1.1).set_opacity(0), run_time=1.2)
        self.remove(flow, tree)

        # ------------------------------------------------ shot 7 · [6:33]
        self.sync(83)
        wi = self.whatif_in("faults spread")
        net = VGroup()
        centers = [[5.6, -2.6, 0], [6.5, -2.05, 0], [6.5, -3.15, 0],
                   [7.3, -2.6, 0], [6.0, -1.62, 0]]
        links = VGroup(*[Line(centers[a], centers[b], stroke_color=GRID_DIM,
                              stroke_width=1.8)
                         for a, b in ((0, 1), (0, 2), (1, 3), (2, 3), (1, 4))])
        for c in centers:
            net.add(Dot(c, radius=0.09, color=INK_DIM))
        self.play(brk.animate.set_opacity(0.15), FadeOut(gap_fill), FadeOut(quench),
                  FadeIn(links), FadeIn(net), run_time=0.9)
        self.play(LaggedStart(*[d.animate.set_color(DANGER) for d in net],
                              lag_ratio=0.35), run_time=1.8)
        self.sync(88.6)
        self.play(FadeOut(wi), run_time=0.8)
        self.wait(0.6)

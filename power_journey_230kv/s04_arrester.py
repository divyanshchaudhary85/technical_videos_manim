"""S04 · Surge Arrester — the gatekeeper (2:40–4:00). Scene t = video t − 160 s.

The S03 surge wave arrives at the substation gate; a zinc-oxide stack
insulates at normal voltage, conducts at surge voltage, clamps the spike.

    manim render -qh s04_arrester.py SurgeArrester
"""

from manim import *

from pj_style import *
from pj_assets import (DotFlow, traveling_bump, arrester, fence, ground_symbol,
                       sld_arrester, sld_transformer, scope_panel)

DUR = 80.0
BUS_Y = 1.7
GY = -2.7  # yard ground level


class SurgeArrester(PJScene):
    def construct(self):
        # ------------------------------------------------ shot 1 · [2:40]
        bus = Line(LEFT * 7.4 + UP * BUS_Y, RIGHT * 7.4 + UP * BUS_Y,
                   stroke_color=HV, stroke_width=3.2)
        ground = Line(LEFT * 7.4, RIGHT * 7.4, stroke_color=GRID_DIM,
                      stroke_width=2).shift(UP * GY)
        gate = fence(width=2.6, n=6).shift(LEFT * 6.4 + UP * GY)
        gate2 = fence(width=1.6, n=4).shift(RIGHT * 5.6 + UP * GY)

        arr = arrester(h=2.0, w=0.5)
        arr.shift(np.array([-3.4, BUS_Y - 0.35, 0]) - arr.top_pt)
        top = arr.top_point()  # live, post-shift
        pedestal = Line(arr.gnd.get_bottom() + DOWN * 0.02, [top[0], GY, 0],
                        stroke_color=STEEL, stroke_width=3)
        drop = Line([top[0], BUS_Y, 0], top, stroke_color=INK_DIM, stroke_width=2.6)

        # the frozen wave from S03, re-entering from the left
        xw = ValueTracker(-6.9)
        surge0 = traveling_bump(xw, -7.4, -3.6, y=BUS_Y, amp=0.7, sigma=0.45)

        self.add(ground, bus, surge0)
        self.play(FadeIn(gate, shift=RIGHT * 0.3), FadeIn(gate2, shift=LEFT * 0.3),
                  run_time=0.9)
        self.play(xw.animate.set_value(-4.6), run_time=1.6, rate_func=rush_from)
        q = self.show_q("what meets that wave at the gate?")
        self.play(LaggedStart(Create(pedestal), Create(drop),
                              FadeIn(arr, shift=UP * 0.2), lag_ratio=0.3),
                  run_time=1.6)
        name = label("surge arrester", 25, INK).next_to(arr, RIGHT, buff=0.4)
        self.play(FadeIn(name, shift=LEFT * 0.2), run_time=0.7)

        # ------------------------------------------------ shot 2 · [2:48]
        self.sync(8)
        self.play(FadeOut(surge0, run_time=0.5),
                  arr.housing.animate.set_stroke(opacity=0.22).set_fill(opacity=0),
                  reveal(arr.discs, run_time=1.2))
        mov = label("zinc-oxide discs (MOV)", 22, FLUX_PURPLE)
        mov.next_to(arr, RIGHT, buff=0.4).shift(DOWN * 0.55)
        self.play(FadeOut(name), FadeIn(mov, shift=LEFT * 0.2), run_time=0.8)

        # ------------------------------------------------ shot 3 · [2:58]
        self.sync(18)
        # V–I characteristic: insulator below the knee, conductor above it
        axes_o = np.array([1.4, -1.9, 0])
        ax_x = Arrow(axes_o, axes_o + RIGHT * 4.6, buff=0, stroke_width=2.2,
                     tip_length=0.16, color=INK_DIM)
        ax_y = Arrow(axes_o, axes_o + UP * 3.1, buff=0, stroke_width=2.2,
                     tip_length=0.16, color=INK_DIM)
        xl = label("current", 19).next_to(ax_x, DOWN, buff=0.08).align_to(ax_x, RIGHT)
        yl = label("voltage", 19).next_to(ax_y.get_end(), UP, buff=0.08)

        def vi(t):  # t in [0,1]: V = t, I = t^25 (extreme nonlinearity)
            return axes_o + RIGHT * 4.0 * t ** 25 + UP * 2.55 * t

        curve = ParametricFunction(vi, t_range=[0, 1.0], stroke_color=SOFT_YELLOW,
                                   stroke_width=3.2)
        self.play(GrowArrow(ax_x), GrowArrow(ax_y), FadeIn(xl), FadeIn(yl),
                  run_time=0.9)
        self.play(Create(curve), run_time=1.8)

        p_norm = Dot(vi(0.62), radius=0.07, color=ELEC_BLUE)
        t_norm = label("normal: ~2 mA", 20, ELEC_BLUE).next_to(p_norm, RIGHT, buff=0.15)
        trickle = DotFlow(Line(top, arr.gnd.get_top()), n=2, rate=0.05,
                          color=ELEC_BLUE, radius=0.03)
        self.play(FadeIn(p_norm, scale=0.5), FadeIn(t_norm), run_time=0.8)
        self.add(trickle)
        self.wait(1.6)

        p_surge = Dot(vi(0.985), radius=0.07, color=DANGER)
        t_surge = label("surge: 10,000+ A", 20, DANGER).next_to(p_surge, UP, buff=0.18).shift(LEFT * 0.6)
        same_v = BraceBetweenPoints(vi(0.62) * [0, 1, 0] + axes_o * [1, 0, 0],
                                    vi(1.0) * [0, 1, 0] + axes_o * [1, 0, 0],
                                    direction=LEFT, color=INK_DIM).shift(LEFT * 0.5)
        same_t = label("barely more voltage", 18).rotate(PI / 2).next_to(same_v, LEFT, buff=0.08)
        self.play(FadeIn(p_surge, scale=0.5), FadeIn(t_surge), run_time=0.8)
        self.play(FadeIn(same_v), FadeIn(same_t), run_time=0.8)

        # ------------------------------------------------ shot 4 · [3:13]
        self.sync(33)
        vi_grp = VGroup(ax_x, ax_y, xl, yl, curve, p_norm, t_norm, p_surge,
                        t_surge, same_v, same_t)
        self.play(vi_grp.animate.scale(0.42).to_corner(DR, buff=0.35).fade(0.55),
                  FadeOut(mov), FadeOut(q), run_time=1.2)

        scope = scope_panel(w=7.0, h=3.3).move_to([2.4, -0.85, 0])
        CLAMP, BIL = 0.95, 1.45
        lvl1 = DashedLine(scope.x0 * RIGHT + scope.get_center() + UP * CLAMP,
                          scope.x1 * RIGHT + scope.get_center() + UP * CLAMP,
                          stroke_color=SOFT_YELLOW, stroke_width=1.8, dash_length=0.09)
        lvl2 = DashedLine(scope.x0 * RIGHT + scope.get_center() + UP * BIL,
                          scope.x1 * RIGHT + scope.get_center() + UP * BIL,
                          stroke_color=DANGER, stroke_width=1.8, dash_length=0.09)
        l1t = label("protective level ≈ 500 kV", 17, SOFT_YELLOW)
        l1t.next_to(lvl1, UP, buff=0.04).align_to(lvl1, LEFT).shift(RIGHT * 0.15)
        l2t = label("equipment limit (BIL) 900 kV", 17, DANGER)
        l2t.next_to(lvl2, UP, buff=0.04).align_to(lvl2, LEFT).shift(RIGHT * 0.15)

        phase = ValueTracker(0.0)
        s_amp = ValueTracker(0.0)  # surge envelope 0..1
        cx, x0, x1 = scope.get_center(), scope.x0, scope.x1
        xi = 0.3  # impulse position within the scope

        def volt(x):
            v = 0.5 * np.sin(TAU * (x / 2.3) - phase.get_value())
            v += s_amp.get_value() * 2.1 * np.exp(-((x - xi) / 0.22) ** 2)
            return v

        def clamped():
            return wave(lambda x: min(volt(x), CLAMP), x0, x1, y0=cx[1],
                        color=HV, width=3.0, x_at=lambda x: x + cx[0])

        def ghosted():
            g = wave(volt, x0, x1, y0=cx[1], color=DANGER, width=2.0,
                     x_at=lambda x: x + cx[0])
            g.set_stroke(opacity=0.4 * min(1.0, 4 * s_amp.get_value()))
            return g

        trace, ghost = always_redraw(clamped), always_redraw(ghosted)
        phase.add_updater(lambda m, dt: m.increment_value(dt * 2.2))
        self.add(phase)
        self.play(Create(scope.frame), Create(scope.axis), run_time=0.9)
        self.add(ghost, trace)
        self.play(Create(lvl1), FadeIn(l1t), Create(lvl2), FadeIn(l2t), run_time=1.2)
        self.wait(1.2)

        # the impulse hits: stack ignites, surge current dives to ground
        stack_glow = RoundedRectangle(corner_radius=0.1, width=0.5, height=1.7,
                                      stroke_width=0, fill_color=LIGHTNING_Y,
                                      fill_opacity=0).move_to(arr.discs)
        gnd_burst = DotFlow(Line(top, arr.gnd.get_top()), n=9, rate=0.9,
                            color=LIGHTNING_Y, radius=0.055)
        gnd_burst.set_opacity(0)
        self.add(stack_glow, gnd_burst)
        self.play(s_amp.animate.set_value(1.0), run_time=0.7, rate_func=rush_into)
        self.play(stack_glow.animate.set_fill(opacity=0.4),
                  gnd_burst.animate.set_opacity(1),
                  Flash(arr.discs.get_center(), color=LIGHTNING_Y, flash_radius=0.7,
                        num_lines=12),
                  run_time=0.7)
        clip = label("clipped — the equipment never sees the peak", 19, SOFT_YELLOW)
        clip.next_to(scope.frame, DOWN, buff=0.15)
        self.play(FadeIn(clip), run_time=0.7)
        self.wait(2.2)

        # ------------------------------------------------ shot 5 · [3:31]
        self.sync(51)
        self.play(s_amp.animate.set_value(0.0), stack_glow.animate.set_fill(opacity=0),
                  gnd_burst.animate.set_opacity(0), FadeOut(clip), run_time=1.8)
        self.remove(gnd_burst, stack_glow)
        reseal = label("…and it reseals", 22, SAFE_GREEN).next_to(arr, RIGHT, buff=0.4)
        valve = label("a pressure-relief valve — for electricity", 21, INK_DIM)
        valve.next_to(scope.frame, DOWN, buff=0.15)
        self.play(FadeIn(reseal, shift=LEFT * 0.2), run_time=0.8)
        self.play(FadeIn(valve), run_time=0.8)
        self.wait(2.0)

        # ------------------------------------------------ shot 6 · [3:43]
        self.sync(63)
        mini_y = -2.0
        mini_bus = Line([-6.6, mini_y, 0], [-1.0, mini_y, 0], stroke_color=HV,
                        stroke_width=2.6)
        a1 = sld_arrester()
        a1.shift(np.array([-5.9, mini_y, 0]) - a1[0].get_start())
        a2 = sld_arrester()
        a2.shift(np.array([-2.6, mini_y, 0]) - a2[0].get_start())
        xf = sld_transformer().scale(0.85).move_to([-1.8, mini_y, 0])
        xf.set_stroke(opacity=0.45)
        twice = label("and again at the transformer", 19)
        twice.next_to(mini_bus, UP, buff=0.5).align_to(mini_bus, LEFT)
        self.play(FadeOut(reseal), FadeOut(valve),
                  Create(mini_bus), FadeIn(a1), FadeIn(a2), FadeIn(xf),
                  FadeIn(twice), run_time=1.6)
        self.play(Indicate(a1, color=SOFT_YELLOW), Indicate(a2, color=SOFT_YELLOW),
                  run_time=1.2)

        # ------------------------------------------------ shot 7 · [3:51]
        self.sync(71)
        wi = self.whatif_in("insulation punctures in a microsecond")
        self.play(arr.animate.set_opacity(0.16), trickle.animate.set_opacity(0),
                  a2.animate.set_opacity(0.16), run_time=0.6)
        self.remove(trickle)
        self.play(s_amp.animate.set_value(1.35), run_time=0.6, rate_func=rush_into)
        crack = jagged_line(xf.get_top() + UP * 0.1, xf.get_bottom() + DOWN * 0.1,
                            seed=21, n=7, amp=0.12, color=DANGER, width=3.5)
        self.play(Create(crack, run_time=0.5),
                  Flash(xf.get_center(), color=DANGER, flash_radius=0.5),
                  xf.animate.set_stroke(DANGER, opacity=0.8))
        self.sync(78.6)
        self.play(FadeOut(wi), run_time=0.8)
        self.wait(0.6)

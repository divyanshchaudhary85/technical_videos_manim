"""S08 · Power Transformer — the heart (7:45–9:15). Scene t = video t − 465 s.

Faraday's law in a steel loop: flux animates around the core, voltage counts
turns, oil breathes through the radiators, and the tap changer nudges the ratio.

    manim render -qh s08_power_transformer.py PowerTransformerScene
"""

from manim import *

from pj_style import *
from pj_assets import (DotFlow, FluxDashes, power_transformer, meter_dial,
                       heat_squiggles)

DUR = 90.0


class PowerTransformerScene(PJScene):
    def construct(self):
        # ------------------------------------------------ shot 1 · [7:45]
        ground = Line(LEFT * 7.4, RIGHT * 7.4, stroke_color=GRID_DIM,
                      stroke_width=2).shift(DOWN * 2.35)
        xf = power_transformer(w=4.4, h=2.9)
        xf.shift(DOWN * 2.35 - xf.tank.get_bottom() + UP * 0.02)
        heart = label("the heart of the station", 24, INK).to_edge(UP, buff=0.5)
        hum = VGroup(*[
            Arc(radius=r, start_angle=-0.5, angle=1.0, stroke_color=INK_DIM,
                stroke_width=1.6, stroke_opacity=0.6
                ).move_arc_center_to(xf.tank.get_right() + RIGHT * 0.1)
            for r in (0.45, 0.7, 0.95)
        ])
        self.add(ground)
        self.play(FadeIn(xf, shift=UP * 0.25), FadeIn(heart), run_time=1.6)
        q = q_chip("230,000 → 4,000 volts… with almost no moving parts?")
        q.to_corner(DL, buff=0.5)
        self.play(Write(q[0], run_time=1.2), Create(q[1], run_time=0.6))
        self.play(LaggedStart(*[FadeIn(a, scale=1.15) for a in hum], lag_ratio=0.25),
                  run_time=0.9)
        self.play(FadeOut(hum), run_time=0.6)
        self.wait(2)

        # ------------------------------------------------ shot 2 · [7:57]
        self.sync(12)
        self.play(xf.tank.animate.set_stroke(opacity=0.22),
                  xf.fins.animate.set_stroke(opacity=0.25),
                  xf[6].animate.set_stroke(opacity=0.25),  # pipes
                  FadeOut(heart),
                  reveal(xf.internals, run_time=1.4))
        src = VGroup(Circle(radius=0.22, stroke_color=HV, stroke_width=2.4),
                     MathTex(r"\sim", font_size=30, color=HV))
        src[1].move_to(src[0])
        src.next_to(xf.hv_coil, LEFT, buff=0.85)
        s_leads = VGroup(
            Line(src[0].get_top(), src[0].get_top() + UP * 0.3, stroke_color=HV, stroke_width=2),
            Line(src[0].get_top() + UP * 0.3,
                 xf.hv_coil[0].get_left() + LEFT * 0.05 + UP * 0.02,
                 stroke_color=HV, stroke_width=2),
        )
        flux = FluxDashes(xf.core_path, n=18, dash=0.13, width=3.8,
                          rate=lambda t: 0.14 * np.sin(TAU * 0.45 * t))
        far = label("Faraday: changing flux → voltage", 22, FLUX_PURPLE)
        far.to_edge(UP, buff=0.5)
        hz = chip("60 Hz", HV, 20).next_to(src, DOWN, buff=0.25)
        self.play(FadeIn(src), Create(s_leads[0]), Create(s_leads[1]),
                  FadeIn(hz), run_time=1.1)
        self.add(flux)
        self.play(FadeIn(far), run_time=0.9)
        self.wait(3)

        # ------------------------------------------------ shot 3 · [8:09]
        self.sync(24)
        bloom = ValueTracker(0.0)

        def lv_wave():
            a = bloom.get_value()
            return wave(lambda x: 0.3 * a * np.sin(TAU * (x / 1.4) - 3 * self.t),
                        0, 2.0, y0=0.4, color=LV, width=2.8,
                        x_at=lambda x: x + 4.4)
        lvw = always_redraw(lv_wave)
        self.add(lvw)
        self.play(Indicate(xf.lv_coil, color=LV, scale_factor=1.06),
                  bloom.animate.set_value(1.0), run_time=1.6)

        same = label("same flux → same volts per turn", 22, INK).to_edge(UP, buff=0.5)
        tagH = chip("40 V", SOFT_YELLOW, 18).next_to(xf.hv_coil[4], LEFT, buff=0.3)
        tagL = chip("40 V", SOFT_YELLOW, 18).next_to(xf.lv_coil[1], RIGHT, buff=0.3)
        self.play(ReplacementTransform(far, same), run_time=0.8)
        self.play(TransformFromCopy(xf.hv_coil[4], tagH),
                  TransformFromCopy(xf.lv_coil[1], tagL), run_time=1.2)
        counts = label("voltage simply counts turns", 21, SOFT_YELLOW)
        counts.next_to(same, DOWN, buff=0.18)
        self.play(FadeIn(counts), run_time=0.8)
        self.wait(2.6)

        # ------------------------------------------------ shot 4 · [8:22]
        self.sync(37)
        ratio = eq(r"\frac{V_p}{V_s}", "=", r"\frac{N_p}{N_s}", size=44)
        ratio.move_to([4.9, 2.55, 0])
        nums = eq(r"\frac{230\ \text{kV}}{4\ \text{kV}}", "=",
                  r"\frac{5750\ \text{turns}}{100\ \text{turns}}", size=36)
        nums.move_to([4.9, 1.05, 0])
        nums[0].set_color(HV)
        nums[2].set_color(INK)
        proper = chip("4.16 kV nominal, to be proper", INK_DIM, 17)
        proper.move_to([4.9, 0.0, 0])
        self.play(FadeOut(same), FadeOut(counts), FadeOut(lvw), Write(ratio),
                  run_time=1.4)
        self.remove(lvw)
        self.play(TransformFromCopy(xf.hv_coil, nums[0]), Write(nums[1]),
                  TransformFromCopy(xf.lv_coil, nums[2]), run_time=1.8)
        self.play(FadeIn(proper, shift=UP * 0.1), run_time=0.7)
        self.wait(2)

        # ------------------------------------------------ shot 5 · [8:33]
        self.sync(48)
        p_chip = chip("100 MW", SOFT_YELLOW, 22).move_to([-6.3, 3.2, 0])
        hv_in = Line(LEFT * 7.4 + UP * 2.6, xf.hv_bushings[0].get_top() + UP * 0.02,
                     stroke_color=HV, stroke_width=2.6)
        lv_out = Line(xf.lv_bushings[2].get_top() + UP * 0.02, RIGHT * 7.4 + UP * 2.6,
                      stroke_color=LV, stroke_width=2.6)
        f_in = DotFlow(hv_in.copy(), n=4, rate=0.12, color=HV, radius=0.045)
        f_out = DotFlow(lv_out.copy(), n=16, rate=0.12, color=LV, radius=0.04)
        trade = eq(r"V \div 57", r"\;\Longrightarrow\;", r"I \times 57", size=34)
        trade[0].set_color(HV)
        trade[2].set_color(LV)
        trade.move_to([0.0, 3.25, 0])
        amps = label("435 A  →  25,000 A", 20, LV).next_to(trade, DOWN, buff=0.15)
        self.play(Create(hv_in), Create(lv_out), FadeIn(p_chip), run_time=1.0)
        self.add(f_in, f_out)
        self.play(p_chip.animate.move_to([6.3, 3.2, 0]), Write(trade),
                  run_time=2.4)
        self.play(FadeIn(amps), run_time=0.7)
        self.wait(1.6)

        # ------------------------------------------------ shot 6 · [8:42]
        self.sync(57)
        self.play(FadeOut(ratio), FadeOut(nums), FadeOut(proper), FadeOut(q),
                  xf.oil.animate.set_fill(opacity=0.16),
                  xf.fins.animate.set_stroke(opacity=1),
                  xf[6].animate.set_stroke(opacity=1),
                  run_time=1.4)
        oil_t = label("mineral oil: insulation + coolant", 19, INK)
        oil_t.move_to([4.55, 1.9, 0])
        loss_t = label("~1 % loss = megawatt-scale heat", 17, INK_DIM)
        loss_t.next_to(oil_t, DOWN, buff=0.14)
        # convection loop: up past the windings, out the top pipe, down the
        # radiator fins, back in the bottom pipe
        tank_r = xf.tank.get_right()[0]
        fins_x = xf.fins.get_center()[0]
        core_x = xf.core.get_center()[0] + 0.9
        top_y = xf.tank.get_top()[1] - 0.55
        bot_y = xf.tank.get_bottom()[1] + 0.45
        loop = VMobject().set_points_smoothly([
            [core_x, bot_y + 0.15, 0], [core_x + 0.15, (top_y + bot_y) / 2, 0],
            [core_x, top_y, 0], [tank_r + 0.1, top_y, 0],
            [fins_x, top_y - 0.35, 0], [fins_x + 0.12, (top_y + bot_y) / 2, 0],
            [fins_x, bot_y - 0.05, 0], [tank_r + 0.1, bot_y, 0],
            [core_x, bot_y + 0.15, 0],
        ])
        oil_flow = DotFlow(loop, n=12, rate=0.055, color=COPPER, radius=0.035)
        heat_marks = heat_squiggles(3, 0.35).move_to(xf.fins.get_top() + UP * 0.35)
        breathe = label("…the transformer breathes", 19, INK_DIM)
        breathe.move_to([4.55, 1.05, 0])
        self.play(FadeIn(oil_t), FadeIn(loss_t), run_time=0.9)
        self.add(oil_flow)
        self.play(FadeIn(heat_marks, shift=UP * 0.15, lag_ratio=0.2), run_time=1.2)
        self.play(FadeIn(breathe), run_time=0.8)
        self.wait(4)

        # ------------------------------------------------ shot 7 · [8:57] tap changer
        self.sync(72)
        top_turns = VGroup(xf.hv_coil[0], xf.hv_coil[1], xf.hv_coil[2])
        self.play(FadeOut(trade), FadeOut(amps), FadeOut(p_chip),
                  FadeOut(tagH), FadeOut(tagL),
                  self.frame.animate.set(height=4.6).move_to(
                      top_turns.get_center() + RIGHT * 1.5 + UP * 0.4),
                  run_time=1.6)
        taps = VGroup(*[Dot(xf.hv_coil[i].get_right() + RIGHT * 0.05, radius=0.045,
                            color=SOFT_YELLOW) for i in range(3)])
        pivot = xf.hv_coil[1].get_right() + RIGHT * 0.75
        arm = Line(pivot, taps[1].get_center() + RIGHT * 0.02,
                   stroke_color=SOFT_YELLOW, stroke_width=3)
        oltc = self.fit(label("on-load tap changer", 22, SOFT_YELLOW))
        oltc.move_to(self.frame.get_center() + UP * 1.55 + RIGHT * 0.4)
        pm = self.fit(chip("±10 % in fine steps", INK_DIM, 19))
        pm.move_to(self.frame.get_center() + UP * 1.05 + RIGHT * 0.4)
        dial = self.fit(meter_dial("kV", r=0.5))
        dial.move_to(self.frame.get_center() + RIGHT * 1.85 + DOWN * 0.6)
        dial_t = self.fit(label("4.00 kV", 20, LV)).next_to(dial, DOWN, buff=0.08)
        self.play(FadeIn(taps, lag_ratio=0.2), Create(arm), FadeIn(oltc),
                  FadeIn(pm), FadeIn(dial), FadeIn(dial_t), run_time=1.6)
        rng_seq = [(0, 12), (2, -18), (1, 6)]  # (tap index, needle nudge °)
        for k, (ti, wob) in enumerate(rng_seq):
            self.play(dial.needle.animate.set_angle(2.0 - wob * DEGREES),
                      run_time=0.55)
            self.play(arm.animate.put_start_and_end_on(
                pivot, taps[ti].get_center() + RIGHT * 0.02),
                dial.needle.animate.set_angle(2.0), run_time=0.7)

        # ------------------------------------------------ shot 8 · [9:07]
        self.sync(82)
        self.play(self.frame.animate.set(height=config.frame_height).move_to(ORIGIN),
                  FadeOut(oltc), FadeOut(pm), FadeOut(dial), FadeOut(dial_t),
                  run_time=1.6)
        honest = chip("real grids step down in stages: 230 → 115 → 12 kV — we jumped once",
                      INK_DIM, 19).to_edge(DOWN, buff=0.45)
        self.play(FadeIn(honest, shift=UP * 0.15), run_time=0.9)
        # micro-beat: without oil, minutes to failure
        oil_flow.suspend_updating()
        hot = label("without oil: minutes", 19, DANGER).move_to([4.9, 0.75, 0])
        self.play(xf.hv_coil.animate.set_stroke(DANGER), FadeIn(hot), run_time=0.7)
        self.play(xf.hv_coil.animate.set_stroke(HV), FadeOut(hot), run_time=0.9)
        oil_flow.resume_updating()
        self.sync(DUR - 0.5)
        self.wait(0.5)

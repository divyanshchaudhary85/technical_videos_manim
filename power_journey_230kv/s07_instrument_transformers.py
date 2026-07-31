"""S07 · Instrument Transformers — the senses (6:40–7:45).
Scene t = video t − 400 s.

CTs and PTs scale a lethal line down to faithful little signals:
senses → brain → muscle, and the billing meter reads the same wires.

    manim render -qh s07_instrument_transformers.py InstrumentTransformers
"""

from manim import *

from pj_style import *
from pj_assets import (DotFlow, ct_ring, pt_unit, capacitor_stack, meter_dial,
                       relay_box, sld_breaker, scope_panel)

DUR = 65.0
BUS_Y = 2.9


class InstrumentTransformers(PJScene):
    def construct(self):
        # ------------------------------------------------ shot 1 · [6:40]
        bus = Line(LEFT * 7.4 + UP * BUS_Y, RIGHT * 7.4 + UP * BUS_Y,
                   stroke_color=HV, stroke_width=3.2)
        flow = DotFlow(Line(LEFT * 7.4 + UP * BUS_Y, RIGHT * 7.4 + UP * BUS_Y),
                       n=10, rate=0.1, color=HV, radius=0.042)
        self.add(bus, flow)

        ring = ct_ring(0.55, 0.36).move_to([-2.8, BUS_Y, 0])
        mystery = T("?", font_size=40, color=SOFT_YELLOW)
        mystery.next_to(ring, DOWN, buff=0.3)
        self.play(FadeIn(ring, scale=1.2), FadeIn(mystery, shift=UP * 0.2),
                  run_time=1.2)
        q = q_chip("how do you take the pulse of a wire you can't touch?")
        q.to_corner(DL, buff=0.55)
        self.play(Write(q[0], run_time=1.1), Create(q[1], run_time=0.6))
        self.play(Wiggle(mystery), run_time=1.0)

        # ------------------------------------------------ shot 2 · [6:50]
        self.sync(10)
        phase = ValueTracker(0.0)
        phase.add_updater(lambda m, dt: m.increment_value(dt * 2.4))
        self.add(phase)

        def mk_wave(x0, x1, y0, amp, color):
            def build():
                return wave(lambda x: amp * np.sin(TAU * (x / 1.8) - phase.get_value()),
                            0, x1 - x0, y0=y0, color=color, width=2.8,
                            x_at=lambda x: x + x0)
            return always_redraw(build)

        waveA = mk_wave(-6.7, -4.4, 1.45, 0.42, HV)
        waveB = mk_wave(-6.7, -4.4, -0.15, 0.12, ELEC_BLUE)
        wA_t = label("1200 A — in the line", 19, HV).move_to([-5.55, 2.25, 0])
        wB_t = label("5 A — in the loop", 19, ELEC_BLUE).move_to([-5.65, 0.45, 0])
        model_t = label("a scale model of the current", 21, INK)
        model_t.move_to([-5.3, -1.1, 0])
        self.play(FadeIn(waveA), FadeIn(wA_t), run_time=0.9)
        self.play(FadeIn(waveB), FadeIn(wB_t), FadeIn(model_t),
                  FadeOut(mystery), run_time=1.0)

        # ------------------------------------------------ shot 3 · [6:57]
        self.sync(17)
        ct_name = label("current transformer  (CT)", 21, INK).move_to([-2.8, 1.75, 0])
        leads = VGroup(
            Line(ring.get_bottom() + LEFT * 0.05, [-2.9, 0.55, 0],
                 stroke_color=COPPER, stroke_width=2),
            Line(ring.get_bottom() + RIGHT * 0.05, [-2.7, 0.55, 0],
                 stroke_color=COPPER, stroke_width=2),
        )
        ammeter = meter_dial("A").move_to([-2.8, 0.0, 0])
        ratioA = chip("1200 A : 5 A", ELEC_BLUE, 21).move_to([-2.8, -1.05, 0])
        onceT = label("line passes through once…", 17).move_to([-1.0, 2.35, 0])
        turnsT = label("…hundreds of turns around the ring", 17).move_to([-0.6, 1.15, 0])
        self.play(FadeIn(ct_name), run_time=0.7)
        self.play(Indicate(ring.winding, color=COPPER), FadeIn(onceT), run_time=1.1)
        self.play(Create(leads[0]), Create(leads[1]), FadeIn(ammeter),
                  FadeIn(turnsT), run_time=1.2)
        needle_upd = ammeter.needle.add_updater(
            lambda m: m.set_angle(2.0 + 0.5 * np.sin(phase.get_value())))
        self.play(FadeIn(ratioA, scale=0.9), run_time=0.8)
        same_t = label("same shape · same timing · safe to handle", 18, INK_DIM)
        same_t.move_to([-4.55, -1.65, 0])
        self.play(ReplacementTransform(model_t, same_t), run_time=0.9)
        self.wait(2.0)

        # ------------------------------------------------ shot 4 · [7:12]
        self.sync(32)
        pt = pt_unit(1.15).scale(1.15)
        pt.shift(np.array([1.6, BUS_Y, 0]) - pt[0].get_start())
        pt_name = label("potential transformer  (PT)", 21, INK).move_to([3.2, 1.9, 0])
        volt = meter_dial("V").move_to([3.3, 0.6, 0])
        vlead = DashedLine(pt[4].get_right() + RIGHT * 0.05, volt.face.get_left(),
                           stroke_color=ELEC_BLUE, stroke_width=1.6, dash_length=0.07)
        ratioV = chip("230,000 V : 115 V", ELEC_BLUE, 21).move_to([2.6, -1.05, 0])
        caps = capacitor_stack().scale(0.9).move_to([0.6, 1.7, 0])
        caps_t = label("(capacitive divider first, at this voltage)", 15, INK_DIM)
        caps_t.move_to([1.5, 0.05, 0])

        waveC = mk_wave(4.6, 6.9, 1.45, 0.42, HV)
        waveD = mk_wave(4.6, 6.9, -0.15, 0.12, ELEC_BLUE)
        wC_t = label("230,000 V", 19, HV).move_to([5.7, 2.25, 0])
        wD_t = label("115 V", 19, ELEC_BLUE).move_to([5.35, 0.45, 0])

        self.play(FadeIn(pt, shift=DOWN * 0.2), FadeIn(pt_name), run_time=1.1)
        self.play(FadeIn(volt), Create(vlead), FadeIn(ratioV, scale=0.9),
                  run_time=1.0)
        self.play(FadeIn(caps, shift=DOWN * 0.1), FadeIn(caps_t), run_time=0.9)
        self.play(FadeIn(waveC), FadeIn(wC_t), FadeIn(waveD), FadeIn(wD_t),
                  run_time=1.0)
        self.wait(2.2)

        # ------------------------------------------------ shot 5 · [7:24]
        self.sync(44)
        self.play(FadeOut(onceT), FadeOut(turnsT), FadeOut(same_t), FadeOut(q),
                  FadeOut(caps_t), run_time=0.7)
        senses = VGroup(ct_ring(0.2, 0.13), capacitor_stack().scale(0.45)
                        ).arrange(RIGHT, buff=0.18)
        s_box = RoundedRectangle(corner_radius=0.1, width=1.5, height=0.85,
                                 stroke_color=ELEC_BLUE, stroke_width=2)
        senses_g = VGroup(s_box, senses.move_to(s_box)).move_to([-4.7, -2.55, 0])
        brain = relay_box().move_to([-1.9, -2.55, 0])
        muscle = sld_breaker(0.5).move_to([0.9, -2.55, 0])
        a1 = Arrow(senses_g.get_right(), brain.get_left(), buff=0.12, color=INK_DIM,
                   stroke_width=2.4, tip_length=0.16)
        a2 = Arrow(brain.get_right(), muscle.get_left(), buff=0.12, color=INK_DIM,
                   stroke_width=2.4, tip_length=0.16)
        s_t = label("senses", 18).next_to(senses_g, DOWN, buff=0.12)
        b_t = label("brain", 18).next_to(brain, DOWN, buff=0.12)
        m_t = label("muscle", 18).next_to(muscle, DOWN, buff=0.12)
        kwh = meter_dial("kWh", r=0.34).move_to([3.4, -2.55, 0])
        a3 = DashedLine(muscle.get_right() + RIGHT * 0.1, kwh.face.get_left(),
                        stroke_color=INK_DIM, stroke_width=1.8, dash_length=0.07)
        k_t = label("…and the billing meter", 18).next_to(kwh, DOWN, buff=0.12)
        self.play(LaggedStart(
            AnimationGroup(FadeIn(senses_g), FadeIn(s_t)),
            AnimationGroup(GrowArrow(a1), FadeIn(brain), FadeIn(b_t)),
            AnimationGroup(GrowArrow(a2), FadeIn(muscle), FadeIn(m_t)),
            lag_ratio=0.45), run_time=2.6)
        self.play(Create(a3), FadeIn(kwh), FadeIn(k_t), run_time=1.0)
        self.wait(1.4)

        # ------------------------------------------------ shot 6 · [7:33]
        self.sync(53)
        wi = self.whatif_in("the station is blind")
        blind = Rectangle(width=1.9, height=0.42, stroke_width=0, fill_color=INK,
                          fill_opacity=0.85).move_to(senses_g.get_center())
        blind_t = T("×  ×", font_size=26, color=BG).move_to(blind)
        self.play(FadeIn(blind, scale=1.1), FadeIn(blind_t),
                  ring.animate.set_opacity(0.2), pt.animate.set_opacity(0.2),
                  FadeOut(vlead), FadeOut(leads), FadeOut(ammeter), FadeOut(volt),
                  run_time=0.9)
        # a fault flares on the line… and nothing trips
        for amp_dot in (0.9, 0.6, 1.0):
            self.play(flow.animate.set_opacity(amp_dot), run_time=0.25)
        no_trip = cross().move_to(muscle.get_center())
        dashes = T("– – –", font_size=26, color=DANGER).move_to(kwh.face.get_center())
        self.play(Create(no_trip), FadeOut(kwh.needle), FadeIn(dashes), run_time=0.9)
        self.sync(63.4)
        self.play(FadeOut(wi), run_time=0.8)
        self.wait(0.6)

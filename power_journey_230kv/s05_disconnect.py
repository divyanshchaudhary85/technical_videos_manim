"""S05 · Disconnect Switch — the break you can see (4:00–5:10).
Scene t = video t − 240 s.

A visible air gap for the crew — and why it must never open under load.

    manim render -qh s05_disconnect.py DisconnectSwitch
"""

from manim import *

from pj_style import *
from pj_assets import (DotFlow, disconnect, person_glyph, padlock_glyph,
                       tag_glyph, lamp_glyph, eye_glyph, sld_breaker)

DUR = 70.0
BUS_Y = 0.9


class DisconnectSwitch(PJScene):
    def construct(self):
        # ------------------------------------------------ shot 1 · [4:00]
        dis = disconnect(span=2.6, post_h=0.7).scale(1.25)
        dis.shift(np.array([0.4, BUS_Y, 0]) - dis.blade.get_center())
        hinge_pt = dis.blade.get_start()
        jaw_pt = dis.blade.get_end()
        bus_l = Line(LEFT * 7.4 + UP * hinge_pt[1], hinge_pt + LEFT * 0.38,
                     stroke_color=HV, stroke_width=3.2)
        bus_r = Line(jaw_pt + RIGHT * 0.38, RIGHT * 7.4 + UP * jaw_pt[1],
                     stroke_color=HV, stroke_width=3.2)
        stand = VGroup(
            Line(dis[0].get_start() + RIGHT * 0.4, dis[0].get_start() + RIGHT * 0.4 + DOWN * 1.9,
                 stroke_color=STEEL, stroke_width=2.6),
            Line(dis[0].get_end() + LEFT * 0.4, dis[0].get_end() + LEFT * 0.4 + DOWN * 1.9,
                 stroke_color=STEEL, stroke_width=2.6),
        )
        ground = Line(LEFT * 7.4, RIGHT * 7.4, stroke_color=GRID_DIM, stroke_width=2)
        ground.move_to(stand.get_bottom() * UP + LEFT * 0)
        person = person_glyph(0.9).move_to([4.6, ground.get_center()[1] + 0.62, 0])

        self.add(ground)
        self.play(Create(bus_l), Create(bus_r), FadeIn(stand), FadeIn(dis),
                  run_time=1.6)
        self.play(FadeIn(person, shift=UP * 0.15), run_time=0.7)
        q = self.show_q("what convinces a crew it's dead?")

        # ------------------------------------------------ shot 2 · [4:11]
        self.sync(11)
        lamp = lamp_glyph()
        code = T("</>", font_size=26, color=INK_DIM)
        eye = eye_glyph().scale(0.8)
        row = VGroup(lamp, code, eye).arrange(RIGHT, buff=1.0).move_to([3.3, 3.0, 0])
        x1, x2 = cross().move_to(lamp).shift(UP * 0.02), cross().move_to(code)
        ok = tick().move_to(eye).shift(DOWN * 0.28 + RIGHT * 0.3)
        self.play(FadeIn(row, lag_ratio=0.25), run_time=1.1)
        self.play(Create(x1), Create(x2), run_time=0.7)
        self.play(Create(ok), run_time=0.6)

        # ------------------------------------------------ shot 3 · [4:18]
        self.sync(18)
        self.play(Rotate(dis.blade, angle=55 * DEGREES, about_point=hinge_pt),
                  run_time=2.2, rate_func=smooth)
        gap_glow = Ellipse(width=1.9, height=0.75, stroke_width=0,
                           fill_color=ELEC_BLUE, fill_opacity=0.13)
        gap_glow.move_to((hinge_pt + jaw_pt) / 2 + UP * 0.32)
        vb = label("visible break", 24, ELEC_BLUE).next_to(gap_glow, UP, buff=0.35)
        self.play(FadeIn(gap_glow, scale=0.6), FadeIn(vb), run_time=1.0)

        lock = padlock_glyph().move_to(stand[0].get_center() + RIGHT * 0.45)
        tag = tag_glyph().next_to(lock, DOWN, buff=0.08)
        lt = label("locked · tagged", 21, SOFT_YELLOW).next_to(lock, RIGHT, buff=0.3)
        self.play(FadeIn(lock, shift=DOWN * 0.2), FadeIn(tag, shift=DOWN * 0.1),
                  FadeIn(lt), run_time=1.0)
        self.wait(1.5)

        # ------------------------------------------------ shot 4 · [4:32] the mistake
        self.sync(32)
        warn = chip("what must NEVER happen", DANGER, 24)
        warn.to_edge(UP, buff=0.5).shift(RIGHT * 2.2)
        self.play(FadeOut(vb), FadeOut(gap_glow), FadeOut(q), FadeOut(row),
                  FadeOut(x1), FadeOut(x2), FadeOut(ok),
                  FadeOut(lock), FadeOut(tag), FadeOut(lt),
                  FadeIn(warn, scale=0.9),
                  Rotate(dis.blade, angle=-55 * DEGREES, about_point=hinge_pt,
                         run_time=1.2))
        flow = DotFlow(Line(LEFT * 7.4 + UP * hinge_pt[1], RIGHT * 7.4 + UP * jaw_pt[1]),
                       n=14, rate=0.12, color=HV, radius=0.045)
        self.add(flow)
        self.wait(0.8)

        vin = vignette(self.frame)
        vin.set_stroke(opacity=0)
        self.add(vin)
        ftick = FrameTick()
        arc = always_redraw(lambda: electric_arc(
            jaw_pt + UP * 0.02, dis.blade.get_end(), seed=ftick()))
        self.add(arc)
        heat = label("arc: thousands of °C", 22, DANGER).move_to([3.7, 2.35, 0])
        nostop = label("the current does not stop", 22, DANGER).next_to(heat, DOWN, buff=0.18)
        self.play(Rotate(dis.blade, angle=48 * DEGREES, about_point=hinge_pt),
                  vin.animate.set_stroke(opacity=0.3),
                  FadeIn(heat), run_time=3.2, rate_func=smooth)
        self.play(FadeIn(nostop),
                  Rotate(dis.blade, angle=10 * DEGREES, about_point=hinge_pt),
                  run_time=2.0)
        self.wait(1.4)
        # reset, quickly and cleanly
        self.remove(arc)
        self.play(Rotate(dis.blade, angle=-58 * DEGREES, about_point=hinge_pt),
                  vin.animate.set_stroke(opacity=0), FadeOut(heat), FadeOut(nostop),
                  FadeOut(warn), run_time=1.2)
        self.remove(vin)

        # ------------------------------------------------ shot 5 · [4:49] the ritual
        self.sync(49)
        brk = sld_breaker().move_to([-4.6, hinge_pt[1], 0])
        b_lbl = label("breaker", 19).next_to(brk, DOWN, buff=0.15)
        one = chip("① breaker interrupts", INK, 21).move_to([-4.2, 3.0, 0])
        self.play(FadeIn(brk), FadeIn(b_lbl), run_time=0.8)
        self.play(FadeIn(one, shift=DOWN * 0.15), Indicate(brk, color=SOFT_YELLOW),
                  run_time=1.0)
        self.play(FadeOut(flow, run_time=0.8))

        two = chip("② disconnect opens — in silence", INK, 21)
        two.next_to(one, DOWN, buff=0.2).align_to(one, LEFT)
        self.play(FadeIn(two, shift=DOWN * 0.15), run_time=0.7)
        self.play(Rotate(dis.blade, angle=55 * DEGREES, about_point=hinge_pt),
                  run_time=2.4, rate_func=smooth)
        ok2 = tick().next_to(two, RIGHT, buff=0.25)
        see = label("safety you can see", 22, SAFE_GREEN)
        see.next_to(dis, UP, buff=0.9).shift(RIGHT * 0.4)
        self.play(Create(ok2), FadeIn(see), run_time=0.9)
        self.wait(1.2)

        # ------------------------------------------------ shot 6 · [5:02]
        self.sync(62)
        wi = self.whatif_in("safety = trusting a lamp")
        lamp2 = lamp_glyph().scale(1.3).next_to(person, UP, buff=0.5)
        self.play(FadeOut(see), FadeOut(one), FadeOut(two), FadeOut(ok2),
                  dis.animate.set_opacity(0.18), FadeIn(lamp2), run_time=0.9)
        for op in (0.5, 0.05, 0.4, 0.0):
            self.play(lamp2.bulb.animate.set_fill(SOFT_YELLOW, opacity=op),
                      run_time=0.45)
        self.sync(68.6)
        self.play(FadeOut(wi), run_time=0.8)
        self.wait(0.6)

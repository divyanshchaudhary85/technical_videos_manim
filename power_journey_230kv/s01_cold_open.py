"""S01 · Cold Open — the paradox (0:00–0:50).

Same power two ways: 2 kV melts the wire, 230 kV loses 1 %.
Narration cues are absolute video timestamps; this scene starts at 0:00.

    manim render -qh s01_cold_open.py ColdOpen
"""

from manim import *

from pj_style import *
from pj_assets import (DotFlow, plant_glyph, house_glyph, catenary)

DUR = 50.0


class ColdOpen(PJScene):
    def construct(self):
        # ------------------------------------------------ shot 1 · [0:00]
        ground = Line(LEFT * 7.2, RIGHT * 7.2, stroke_color=GRID_DIM,
                      stroke_width=2).shift(DOWN * 2.4)
        plant = plant_glyph().shift(LEFT * 5.7 + DOWN * 1.85)
        city = VGroup(*[house_glyph(0.62) for _ in range(3)])
        city.arrange(RIGHT, buff=0.18, aligned_edge=DOWN).shift(RIGHT * 5.35 + DOWN * 2.03)
        measure = DashedLine(plant.get_bottom() + DOWN * 0.28 + RIGHT * 0.4,
                             city.get_bottom() + DOWN * 0.28 + LEFT * 0.4,
                             stroke_color=INK_DIM, stroke_width=1.6, dash_length=0.09)
        miles = label("100 miles", 24).next_to(measure, DOWN, buff=0.12)
        mw = chip("100 MW", SOFT_YELLOW).next_to(city, UP, buff=0.35)

        self.play(Create(ground, run_time=0.8),
                  FadeIn(plant, shift=UP * 0.2), FadeIn(city, shift=UP * 0.2))
        self.play(Create(measure, run_time=0.9), FadeIn(miles), FadeIn(mw))

        # ------------------------------------------------ shot 2 · [0:04]
        self.sync(4)
        p_eq = eq("P", "=", "V", r"\cdot", "I", size=54).move_to(UP * 2.7)
        p_eq.set_color_by_tex_to_color_map({"V": ELEC_BLUE, "I": HV})
        self.play(Write(p_eq), run_time=1.6)
        self.add(glow(p_eq, SOFT_YELLOW, max_width=10, opacity=0.12))

        # see-saw: push hard (V big) … or push a lot (I big)
        V, I = p_eq[2], p_eq[4]
        self.sync(9)
        self.play(V.animate.scale(1.45), I.animate.scale(0.7), run_time=0.9)
        self.play(V.animate.scale(1 / 1.45), I.animate.scale(1 / 0.7), run_time=0.7)
        self.play(I.animate.scale(1.45), V.animate.scale(0.7), run_time=0.9)

        # ------------------------------------------------ shot 3 · [0:15]
        self.sync(15)
        vals_low = VGroup(chip("2,000 V", ELEC_BLUE, 24),
                          MathTex(r"\rightarrow", font_size=30, color=INK_DIM),
                          chip("50,000 A", HV, 24)).arrange(RIGHT, buff=0.25)
        vals_low.next_to(p_eq, DOWN, buff=0.45)
        wire = Line(plant.get_top() + UP * 0.05, city[0].get_top() + UP * 0.35,
                    stroke_color=ELEC_BLUE, stroke_width=3.2)
        wire_glow = glow(wire, ELEC_BLUE)
        flood = DotFlow(wire, n=18, rate=0.16, color=ELEC_BLUE, radius=0.045)
        self.play(FadeIn(vals_low, shift=DOWN * 0.2),
                  V.animate.scale(1 / 0.7), I.animate.scale(1 / 1.45))
        self.play(Create(wire), FadeIn(wire_glow), run_time=1.0)
        self.add(flood)

        self.sync(20)
        loss_eq = eq("P_{\\text{loss}}", "=", "I^2", "R", size=48)
        loss_eq.next_to(vals_low, DOWN, buff=0.45)
        box = SurroundingRectangle(loss_eq[2], color=HV, stroke_width=2.4, buff=0.08)
        self.play(Write(loss_eq), run_time=1.4)
        self.play(Create(box), run_time=0.6)

        # ------------------------------------------------ shot 4 · [0:26]
        self.sync(26)
        sub = eq(r"(50{,}000)^2 \times 5\,\Omega", "=", r"12.5\ \text{GW}", size=44)
        sub.next_to(loss_eq, DOWN, buff=0.4)
        sub[2].set_color(DANGER)
        self.play(Write(sub), run_time=1.6)

        # loss vs delivered bars (log-free: absurdity by sheer height)
        bar_lost = Rectangle(width=0.55, height=2.6, stroke_width=0,
                             fill_color=DANGER, fill_opacity=0.85)
        bar_sent = Rectangle(width=0.55, height=0.15, stroke_width=0,
                             fill_color=SAFE_GREEN, fill_opacity=0.9)
        bars = VGroup(bar_lost, bar_sent).arrange(RIGHT, buff=0.5, aligned_edge=DOWN)
        bars.move_to(LEFT * 4.6 + UP * 0.75, aligned_edge=DOWN)
        lb1 = label("lost 12.5 GW", 20, DANGER).next_to(bar_lost, UP, buff=0.1)
        lb2 = label("sent 0.1 GW", 20, SAFE_GREEN).next_to(bar_sent, UP, buff=0.1)
        self.play(GrowFromEdge(bar_lost, DOWN), GrowFromEdge(bar_sent, DOWN),
                  FadeIn(lb1), FadeIn(lb2), run_time=1.2)

        # the wire cooks: glow to white, then breaks into drifting shards
        self.sync(31)
        self.play(wire.animate.set_stroke(WHITE, width=6),
                  wire_glow.animate.set_color(HV).set_stroke(opacity=0.7),
                  run_time=1.6)
        flood.clear_updaters()
        shards = VGroup(*[
            Line(wire.point_from_proportion(k / 12),
                 wire.point_from_proportion((k + 0.7) / 12),
                 stroke_color=WHITE, stroke_width=5)
            for k in range(12)
        ])
        self.remove(wire)
        self.add(shards)
        self.play(Flash(wire.get_center(), color=WHITE, line_length=0.5,
                        num_lines=14, flash_radius=0.9),
                  FadeOut(flood, run_time=0.4), FadeOut(wire_glow, run_time=0.4))
        self.play(LaggedStart(*[
            FadeOut(s, shift=UP * 0.3 * np.sin(2.1 * i) + DOWN * 0.2 * np.cos(1.3 * i),
                    scale=0.6)
            for i, s in enumerate(shards)
        ], lag_ratio=0.04), run_time=1.4)

        # ------------------------------------------------ shot 5 · [0:36]
        self.sync(36)
        vals_high = VGroup(chip("230,000 V", ELEC_BLUE, 24),
                           MathTex(r"\rightarrow", font_size=30, color=INK_DIM),
                           chip("435 A", HV, 24)).arrange(RIGHT, buff=0.25)
        vals_high.move_to(vals_low)
        wire2 = Line(wire.get_start(), wire.get_end(), stroke_color=HV, stroke_width=3.2)
        calm = DotFlow(wire2, n=4, rate=0.10, color=HV, radius=0.045)
        self.play(ReplacementTransform(vals_low, vals_high),
                  Create(wire2), run_time=1.2)
        self.add(calm)

        pct = eq(r"\approx 1\%\ \text{lost}", size=40, color=SAFE_GREEN)
        pct.move_to(sub).align_to(sub, LEFT)
        div = chip("÷ 13,000", SAFE_GREEN, 26)
        div.next_to(bar_lost, RIGHT, buff=0.15).align_to(bar_lost, UP)
        self.play(FadeOut(sub, shift=DOWN * 0.2), FadeIn(pct, shift=DOWN * 0.2),
                  bar_lost.animate.stretch_to_fit_height(0.04, about_edge=DOWN),
                  lb1.animate.set_opacity(0.25),
                  run_time=1.4)
        self.play(FadeIn(div, scale=1.4), run_time=0.6)

        # ------------------------------------------------ shot 6 · [0:46]
        self.sync(46)
        keep = VGroup(loss_eq, box)
        note = label("single-phase arithmetic — three-phase shifts constants, not conclusions",
                     17).set_opacity(0.6).to_corner(DR, buff=0.35)
        self.play(
            *[FadeOut(m) for m in (p_eq, vals_high, pct, bars, lb1, lb2, div,
                                   measure, miles, mw, plant, city, ground)],
            keep.animate.to_edge(UP, buff=0.7),
            wire2.animate.put_start_and_end_on(LEFT * 7.4 + DOWN * 0.5,
                                               RIGHT * 7.4 + DOWN * 0.5),
            FadeIn(note),
            run_time=2.0,
        )
        self.sync(DUR - 0.5)
        self.wait(0.5)

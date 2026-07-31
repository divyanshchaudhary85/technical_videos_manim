"""S02 · Roadmap — the route (0:50–1:20). Scene-local t = video t − 50 s.

The journey's single-line diagram appears in silhouette mode; the same
`SingleLine` builder returns in S10 with real symbols, so they match.

    manim render -qh s02_roadmap.py Roadmap
"""

from manim import *

from pj_style import *
from pj_assets import DotFlow, SingleLine

DUR = 30.0


class Roadmap(PJScene):
    def construct(self):
        # carry-over from S01: the lone HV wire + boxed loss equation
        wire0 = Line(LEFT * 7.4 + DOWN * 0.5, RIGHT * 7.4 + DOWN * 0.5,
                     stroke_color=HV, stroke_width=3.2)
        loss_eq = eq("P_{\\text{loss}}", "=", "I^2", "R", size=48).to_edge(UP, buff=0.7)
        box = SurroundingRectangle(loss_eq[2], color=HV, stroke_width=2.4, buff=0.08)
        self.add(wire0, loss_eq, box)

        # ------------------------------------------------ shot 1 · [0:50]
        chip_hi = chip("high voltage — distance", HV, 24).move_to(UP * 1.35 + LEFT * 3.2)
        chip_lo = chip("low voltage — people", LV, 24).move_to(DOWN * 1.9 + RIGHT * 3.2)
        self.play(FadeIn(chip_hi, shift=RIGHT * 0.3), run_time=0.8)
        self.play(FadeIn(chip_lo, shift=LEFT * 0.3), run_time=0.8)
        self.sync(5)
        self.play(FadeOut(chip_hi), FadeOut(chip_lo),
                  FadeOut(loss_eq), FadeOut(box), run_time=0.8)

        # ------------------------------------------------ shot 2 · [0:57]
        self.sync(7)
        sil = SingleLine(bus_y=-0.5)
        sil.build("silhouette")
        d = sil.devices

        # the S01 wire becomes the diagram's HV bus
        self.play(Transform(wire0, d["hv_bus"]), FadeIn(d["src"], shift=RIGHT * 0.3),
                  run_time=1.2)
        hv_chip = chip("230 kV", HV, 22).next_to(d["towers"][0], UP, buff=0.4)
        self.play(FadeIn(d["towers"]), FadeIn(hv_chip, scale=0.8), run_time=0.8)

        self.play(Create(d["fence"][0]), Write(d["fence"][1]), run_time=1.1)
        ghosts = VGroup(d["ghost_arrester"], d["ghost_disconnect"], d["ghost_breaker"],
                        d["ghost_sensors"], d["ghost_xfmr"])
        self.play(LaggedStart(*[FadeIn(gh, scale=0.85) for gh in ghosts],
                              lag_ratio=0.18), run_time=1.6)

        title = label("THE JOURNEY:  230 kV  →  YOUR STREET", 26, INK)
        title.to_edge(UP, buff=0.55)
        self.play(Write(title), run_time=1.4)

        flow_hv = DotFlow(sil.hv_path, n=9, rate=0.085, color=HV, radius=0.042)
        self.add(flow_hv)

        # ------------------------------------------------ shot 3 · [1:10]
        self.sync(20)
        lv_chip = chip("4 kV", LV, 22).next_to(d["pole"], UP, buff=0.4)
        self.play(Create(d["lv_bus"]), FadeIn(d["pole"]), run_time=1.0)
        self.play(FadeIn(d["house"], shift=UP * 0.2), FadeIn(lv_chip, scale=0.8),
                  run_time=0.8)
        flow_lv = DotFlow(sil.lv_path, n=6, rate=0.11, color=LV, radius=0.038)
        self.add(flow_lv)

        legend = legend_chips().to_corner(UL, buff=0.4)
        self.play(FadeIn(legend), run_time=0.7)

        # ------------------------------------------------ shot 4 · [1:16]
        self.sync(26)
        self.play(LaggedStart(*[
            Indicate(gh, color=INK, scale_factor=1.12) for gh in ghosts
        ], lag_ratio=0.3), run_time=3.0)
        self.sync(DUR - 0.4)
        self.wait(0.4)

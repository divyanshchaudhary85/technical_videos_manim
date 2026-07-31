"""S10 · Assembly Recap — the whole journey (10:30–11:20).
Scene t = video t − 630 s.

The full single-line diagram (same `SingleLine` layout as S02) rebuilds
piece by piece as the narrator replays the journey; each device lights up
as it is named.

    manim render -qh s10_recap.py AssemblyRecap
"""

from manim import *

from pj_style import *
from pj_assets import DotFlow, SingleLine

DUR = 50.0


class AssemblyRecap(PJScene):
    def construct(self):
        sld = SingleLine(bus_y=-0.35)
        sld.build("full")
        d = sld.devices

        def tag(name, target, dy=-0.62, size=15):
            t = label(name, size).next_to(target, DOWN, buff=0.12)
            return t

        # ------------------------------------------------ shot 1 · [10:30]
        title = label("THE JOURNEY:  230 kV  →  YOUR STREET", 24, INK)
        title.to_edge(UP, buff=0.5)
        legend = legend_chips().to_corner(UL, buff=0.4)
        d["fence"][0].set_stroke(opacity=0.5)
        d["fence"][1].set_opacity(0.5)
        skeleton = VGroup(d["hv_bus"], d["lv_bus"]).copy().set_stroke(opacity=0.18)
        self.add(skeleton)
        self.play(FadeIn(title), FadeIn(legend), FadeIn(d["fence"]), run_time=1.4)

        # ------------------------------------------------ shot 2 · [10:34]
        self.sync(4)
        ghost_eq = eq("P_{\\text{loss}}", "=", "I^2", "R", size=30)
        ghost_eq.set_opacity(0.55).move_to([-4.6, 1.7, 0])
        hv_chip = chip("230 kV", HV, 19).move_to([-5.9, 1.15, 0])
        self.play(FadeIn(d["src"], shift=RIGHT * 0.2), Create(d["hv_bus"]),
                  FadeIn(ghost_eq), FadeIn(hv_chip), run_time=1.6)
        flow_hv = DotFlow(sld.hv_path, n=9, rate=0.085, color=HV, radius=0.04)
        self.add(flow_hv)

        # ------------------------------------------------ shot 3 · [10:41]
        self.sync(11)
        t_towers = label("towers · insulators · shield wires", 15)
        t_towers.next_to(d["towers"], UP, buff=0.35)
        self.play(FadeIn(d["towers"]), FadeIn(t_towers), run_time=0.9)
        self.play(Indicate(d["towers"], color=STEEL, scale_factor=1.18),
                  FadeOut(ghost_eq), run_time=1.0)

        # ------------------------------------------------ shot 4 · [10:49]
        self.sync(19)
        t_arr = tag("arrester", d["arrester"])
        self.play(FadeIn(d["arrester"]), FadeIn(t_arr), run_time=0.8)
        self.play(Indicate(d["arrester"], color=LIGHTNING_Y), run_time=0.8)

        # ------------------------------------------------ shot 5 · [10:53]
        self.sync(23)
        t_dis = label("disconnect", 15).next_to(d["disconnect"], UP, buff=0.18).shift(LEFT * 0.55)
        self.play(FadeIn(d["disconnect"]), FadeIn(t_dis), run_time=0.7)
        blade = d["disconnect"].blade
        hinge = blade.get_start()
        self.play(Rotate(blade, angle=30 * DEGREES, about_point=hinge), run_time=0.5)
        self.play(Rotate(blade, angle=-30 * DEGREES, about_point=hinge), run_time=0.5)
        t_brk = label("breaker", 15).next_to(d["breaker"], UP, buff=0.18).shift(RIGHT * 0.35)
        self.play(FadeIn(d["breaker"]), FadeIn(t_brk),
                  Indicate(d["breaker"], color=DANGER), run_time=0.9)
        t_sen = label("CT · PT → relay", 15).next_to(d["relay"], DOWN, buff=0.12)
        self.play(FadeIn(d["ct"]), FadeIn(d["pt"]), FadeIn(d["relay"]),
                  Create(d["signals"]), FadeIn(t_sen), run_time=1.4)

        # ------------------------------------------------ shot 6 · [11:03]
        self.sync(33)
        t_xf = tag("transformer", d["xfmr"], size=15)
        self.play(FadeIn(d["xfmr"]), FadeIn(t_xf), run_time=0.8)
        ratio_chip = chip("57 : 1", SOFT_YELLOW, 18).move_to([0.75, 0.75, 0])
        lv_chip = chip("4 kV", LV, 19).move_to([3.3, 0.65, 0])
        self.play(Flash(d["xfmr"].get_center(), color=SOFT_YELLOW, flash_radius=0.55),
                  FadeIn(ratio_chip, scale=0.85), run_time=0.8)
        self.play(Create(d["lv_bus"]), FadeIn(d["pole"]), FadeIn(d["house"]),
                  FadeIn(lv_chip), run_time=1.2)
        flow_lv = DotFlow(sld.lv_path, n=7, rate=0.11, color=LV, radius=0.036)
        self.add(flow_lv)
        d["house"].window.set_fill(opacity=0.85)

        # ------------------------------------------------ shot 7 · [11:09]
        self.sync(39)
        t_rec = tag("recloser", d["recloser"])
        t_fuse = tag("fuse", d["fuse"])
        self.play(FadeIn(d["recloser"]), FadeIn(t_rec),
                  Indicate(d["recloser"], color=LV), run_time=0.9)
        self.play(FadeIn(d["fuse"]), FadeIn(t_fuse),
                  Indicate(d["fuse"], color=SOFT_YELLOW), run_time=0.9)

        # ------------------------------------------------ shot 8 · [11:15] runway
        self.sync(45)
        story = label("every box on this diagram is a story that once ended badly",
                      19, INK_DIM).to_edge(DOWN, buff=0.5)
        order = [d["src"], d["towers"], d["arrester"], d["disconnect"], d["breaker"],
                 d["relay"], d["xfmr"], d["recloser"], d["fuse"], d["house"]]
        self.play(FadeIn(story),
                  LaggedStart(*[Indicate(m, color=INK, scale_factor=1.1)
                                for m in order], lag_ratio=0.18),
                  run_time=3.4)
        self.sync(DUR - 0.4)
        self.wait(0.4)

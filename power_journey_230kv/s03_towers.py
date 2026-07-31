"""S03 · Towers, Conductors & Insulator Strings (1:20–2:40). Scene t = video t − 80 s.

Why towers are tall, why insulator discs stack, what shield wires do.
Ends on a frozen million-volt surge wave — S04 picks it up at the gate.

    manim render -qh s03_towers.py TowersAndInsulators
"""

from manim import *

from pj_style import *
from pj_assets import (traveling_bump, lattice_tower, insulator_string,
                       catenary, lightning_bolt, tree_glyph, truck_glyph,
                       ground_symbol)

DUR = 80.0
GROUND_Y = -3.1


class TowersAndInsulators(PJScene):
    def construct(self):
        # ------------------------------------------------ shot 1 · [1:20]
        ground = Line(LEFT * 7.4, RIGHT * 7.4, stroke_color=GRID_DIM,
                      stroke_width=2).shift(UP * GROUND_Y)
        self.add(ground)
        q = self.show_q("why 40 m of steel, to hold up three wires?")

        tower = lattice_tower(h=4.4, arm_w=3.2)
        tower.shift(UP * GROUND_Y)  # base on the ground; markers ride along
        self.play(LaggedStart(
            Create(tower.legs), Create(tower.braces),
            Create(tower.arm), Create(tower[3]), Create(tower.peaks),
            lag_ratio=0.35, run_time=3.2))

        brace = BraceBetweenPoints([-2.3, GROUND_Y, 0], [-2.3, GROUND_Y + 4.4, 0],
                                   direction=LEFT, color=INK_DIM)
        htxt = label("≈ 40 m", 24).next_to(brace, LEFT, buff=0.12)
        self.play(FadeIn(brace), FadeIn(htxt), run_time=0.9)

        # insulator strings + conductors + shield wires (live attachment pts)
        arm_pts = tower.arm_points()
        peak_pts = tower.peak_points()
        strings = VGroup(*[insulator_string(12).scale(0.62).move_to(p, aligned_edge=UP)
                           for p in arm_pts])
        cond_pts = [s.get_bottom() + DOWN * 0.02 for s in strings]
        conductors = VGroup(*[
            VGroup(catenary([-7.6, p[1] + 0.55, 0], p, sag=0.5),
                   catenary(p, [7.6, p[1] + 0.55, 0], sag=0.5))
            for p in cond_pts
        ])
        shields = VGroup(*[
            VGroup(catenary([-7.6, p[1] + 0.4, 0], p, sag=0.28, color=INK_DIM, width=1.8),
                   catenary(p, [7.6, p[1] + 0.4, 0], sag=0.28, color=INK_DIM, width=1.8))
            for p in peak_pts
        ])
        self.play(LaggedStart(*[FadeIn(s, shift=DOWN * 0.2) for s in strings],
                              lag_ratio=0.2), run_time=1.2)
        self.play(*[Create(c, run_time=1.4) for c in conductors],
                  *[Create(s, run_time=1.4) for s in shields])

        # ------------------------------------------------ shot 2 · [1:27]
        self.sync(7)
        halo = Circle(radius=1.0, stroke_width=0, fill_color=ELEC_BLUE,
                      fill_opacity=0.10).move_to(cond_pts[0])
        halo2 = Circle(radius=0.6, stroke_width=0, fill_color=ELEC_BLUE,
                       fill_opacity=0.12).move_to(cond_pts[0])
        air = label("the insulation is air", 25, ELEC_BLUE)
        air.next_to(halo, LEFT, buff=0.25).shift(UP * 0.9)
        self.play(FadeIn(halo, scale=0.6), FadeIn(halo2, scale=0.6), FadeIn(air),
                  run_time=1.2)

        clr = DoubleArrow([cond_pts[2][0] + 1.6, cond_pts[2][1] - 0.1, 0],
                          [cond_pts[2][0] + 1.6, GROUND_Y, 0],
                          buff=0, stroke_width=2.6, tip_length=0.16, color=INK_DIM)
        clr_t = label("clearance ≈ 8 m+", 21).rotate(PI / 2).next_to(clr, RIGHT, buff=0.14)
        truck = truck_glyph().move_to([7.0, GROUND_Y + 0.22, 0])
        tree = tree_glyph().move_to([-4.9, GROUND_Y + 0.45, 0])
        self.play(GrowArrow(clr), FadeIn(clr_t), FadeIn(tree), run_time=1.0)
        self.play(truck.animate.shift(LEFT * 10.5), run_time=4.0, rate_func=linear)

        # ------------------------------------------------ shot 3 · [1:41]
        self.sync(21)
        self.play(FadeOut(halo), FadeOut(halo2), FadeOut(air), FadeOut(clr),
                  FadeOut(clr_t), FadeOut(brace), FadeOut(htxt), FadeOut(q),
                  FadeOut(tree), FadeOut(truck),
                  self.frame.animate.set(height=8 * 0.62).move_to([1.5, 0.15, 0]),
                  run_time=1.6)

        ph_labels = VGroup(*[
            T("ABC"[i], font_size=22, color=HV).scale(0.62).next_to(
                cond_pts[i], DOWN, buff=0.14)
            for i in range(3)
        ])
        phase = ValueTracker(0)
        panel = VGroup()
        for i in range(3):
            y0 = 1.25 - 0.62 * i

            def mk(i=i, y0=y0):
                return wave(lambda x: 0.22 * np.sin(TAU * (x / 1.9) - phase.get_value()
                                                    - i * TAU / 3),
                            0, 2.4, y0=y0, color=HV, width=2.4,
                            x_at=lambda x: x + 3.15)
            panel.add(always_redraw(mk))
        hz = self.fit(chip("60 Hz", HV, 22)).move_to([3.6, 2.25, 0])
        deg = self.fit(label("120° apart", 20)).next_to(hz, RIGHT, buff=0.18)
        phase.add_updater(lambda m, dt: m.increment_value(dt * TAU * 0.8))
        self.add(phase)
        self.play(FadeIn(ph_labels, lag_ratio=0.3), FadeIn(panel), FadeIn(hz),
                  FadeIn(deg), run_time=1.4)
        self.wait(4.0)

        # ------------------------------------------------ shot 4 · [1:51]
        self.sync(31)
        s0 = strings[0]
        self.play(FadeOut(panel), FadeOut(hz), FadeOut(deg), FadeOut(ph_labels),
                  strings[1].animate.set_opacity(0.22),
                  strings[2].animate.set_opacity(0.22),
                  conductors.animate.set_stroke(opacity=0.3),
                  self.frame.animate.set(height=8 * 0.31).move_to(
                      s0.get_center() + RIGHT * 0.85 + DOWN * 0.05),
                  run_time=1.8)
        self.remove(phase)

        steel_tag = self.fit(label("0 V  (steel)", 22))
        steel_tag.next_to(s0.get_top(), UP, buff=0.05).shift(LEFT * 0.42)
        hot_tag = self.fit(label("230 kV", 22, HV))
        hot_tag.next_to(s0.get_bottom(), DOWN, buff=0.07).shift(LEFT * 0.3)
        self.play(FadeIn(steel_tag), FadeIn(hot_tag), run_time=0.8)

        # voltage divides down the chain: discs tint from hot end to steel
        n = len(s0.discs)
        tints = [interpolate_color(STEEL, HV, (i + 1) / n) for i in range(n)]
        self.play(LaggedStart(*[
            s0.discs[n - 1 - k].animate.set_stroke(tints[n - 1 - k]).set_fill(
                interpolate_color(BG, tints[n - 1 - k], 0.3), opacity=1)
            for k in range(n)
        ], lag_ratio=0.1), run_time=2.4)
        per = self.fit(chip("230 kV ÷ ~14 discs ≈ 16 kV each", SOFT_YELLOW, 21))
        self.in_frame(per, 0.34, 0.28)
        self.play(FadeIn(per, shift=LEFT * 0.1), run_time=0.8)

        # ------------------------------------------------ shot 5 · [2:08]
        self.sync(48)
        fh = self.frame.height
        drops = VGroup(*[
            Line(ORIGIN, (DOWN * 0.16 + LEFT * 0.05) * fh / 8,
                 stroke_color=ELEC_BLUE, stroke_width=1.6, stroke_opacity=0.7
                 ).move_to(self.frame.get_center() +
                           np.array([(k % 4 - 1.2) * 0.8 * fh / 2.5,
                                     fh / 2 + 0.3 * (k // 4) * fh / 2.5, 0]))
            for k in range(8)
        ])
        self.play(drops.animate.shift(DOWN * fh * 0.9).set_opacity(0),
                  run_time=1.6, rate_func=rush_into)
        self.remove(drops)

        creep = VMobject(stroke_color=ELEC_BLUE, stroke_width=2.6)
        pts = []
        for d in s0.discs:
            pts += [d.get_top() + LEFT * 0.02, d.get_left() + DOWN * 0.01,
                    d.get_bottom() + LEFT * 0.06]
        creep.set_points_smoothly(pts)
        path_tag = self.fit(label("surface path ≈ 3× longer", 21, ELEC_BLUE))
        self.in_frame(path_tag, 0.34, -0.1)
        self.play(Create(creep), FadeIn(path_tag), run_time=2.2)
        self.play(creep.animate.set_stroke(opacity=0.15), run_time=0.9)

        # ------------------------------------------------ shot 6 · [2:15]
        self.sync(55)
        self.play(FadeOut(per), FadeOut(path_tag), FadeOut(creep),
                  FadeOut(steel_tag), FadeOut(hot_tag),
                  strings[1].animate.set_opacity(1),
                  strings[2].animate.set_opacity(1),
                  conductors.animate.set_stroke(opacity=1),
                  self.frame.animate.set(height=8 * 0.78).move_to([0.4, 0.35, 0]),
                  run_time=1.8)

        sh_tag = self.fit(label("shield wires — 0 V, grounded", 22, SAFE_GREEN))
        sh_tag.move_to([2.7, 2.6, 0])
        self.play(*[s.animate.set_stroke(SAFE_GREEN, opacity=1) for s in shields],
                  FadeIn(sh_tag), run_time=1.0)

        strike_pt = shields[1][1].point_from_proportion(0.4)
        bolt = lightning_bolt(strike_pt + UP * 2.6 + RIGHT * 0.6, strike_pt)
        self.play(FadeIn(bolt, run_time=0.12),
                  Flash(strike_pt, color=LIGHTNING_Y, flash_radius=0.5, num_lines=10))
        # charge drains along the shield wire, down the tower legs, into earth
        base_r = tower.base_points()[1]
        drain_path = VMobject().set_points_as_corners(
            [strike_pt, peak_pts[1], base_r + UP * 0.02, base_r + DOWN * 0.05])
        surge_dots = VGroup(*[Dot(radius=0.05, color=LIGHTNING_Y) for _ in range(6)])
        self.play(FadeOut(bolt, run_time=0.5), LaggedStart(*[
            MoveAlongPath(dot, drain_path, run_time=1.3, rate_func=rush_into)
            for dot in surge_dots
        ], lag_ratio=0.12))
        gnd = ground_symbol(0.5).move_to(base_r + DOWN * 0.3)
        self.play(FadeOut(surge_dots, run_time=0.3), FadeIn(gnd),
                  Flash(base_r, color=SAFE_GREEN, flash_radius=0.4))

        # ------------------------------------------------ shot 7 · [2:28]
        self.sync(68)
        wi = self.whatif_in("a 1,000,000 V wave, heading for the substation")
        self.play(*[s.animate.set_stroke(GRID_DIM, opacity=0.25) for s in shields],
                  FadeOut(sh_tag), FadeOut(gnd), run_time=0.7)

        cat_r = conductors[1][1]  # middle phase, right-hand span
        xa, xb = cond_pts[1][0], 7.6

        def y_on_cond(x):
            a = np.clip((x - xa) / (xb - xa), 0, 1)
            return cat_r.point_from_proportion(a)[1]

        strike2 = np.array([2.3, y_on_cond(2.3), 0])
        bolt2 = lightning_bolt(strike2 + UP * 2.8 + RIGHT * 0.8, strike2, seed=9)
        self.play(FadeIn(bolt2, run_time=0.12),
                  Flash(strike2, color=LIGHTNING_Y, flash_radius=0.6, num_lines=12))

        # the surge wave races along the conductor toward frame right
        xw = ValueTracker(strike2[0])
        surge = traveling_bump(xw, strike2[0] - 0.6, 8.2, y=y_on_cond,
                               amp=0.7, sigma=0.45)
        self.add(surge)
        self.play(FadeOut(bolt2, run_time=0.4),
                  xw.animate.set_value(6.9), run_time=1.9, rate_func=rush_into)

        # ------------------------------------------------ shot 8 · [2:37] freeze
        frozen = surge.copy().clear_updaters()
        self.remove(surge)
        self.add(frozen)
        self.sync(76)
        self.play(FadeOut(wi), run_time=0.8)
        self.sync(DUR - 0.5)
        self.wait(0.5)

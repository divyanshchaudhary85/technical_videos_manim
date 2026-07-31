"""S09 · Feeder Protection — recloser & fused cutouts (9:15–10:30).
Scene t = video t − 555 s.

Most faults fix themselves: the recloser tries again; fuses drop open and
dangle to flag the permanent ones. Coordination keeps blackouts tiny.

    manim render -qh s09_feeder_protection.py FeederProtection
"""

from manim import *

from pj_style import *
from pj_assets import (DotFlow, utility_pole, recloser, fused_cutout, house_glyph,
                       tree_glyph, kite_glyph, squirrel_glyph, state_chip)

DUR = 75.0
GY = -2.8       # ground
FY = -0.42      # feeder height (pole arms)


class FeederProtection(PJScene):
    def construct(self):
        # ------------------------------------------------ shot 1 · [9:15]
        ground = Line(LEFT * 7.4, RIGHT * 7.4, stroke_color=GRID_DIM,
                      stroke_width=2).shift(UP * GY)
        station = VGroup(
            RoundedRectangle(corner_radius=0.1, width=1.6, height=1.7,
                             stroke_color=GRID_DIM, stroke_width=2),
            label("SUBSTATION", 13).set_opacity(0.8),
        )
        station[1].next_to(station[0], UP, buff=0.08)
        station.shift(LEFT * 6.55 + UP * (GY + 0.85 + 0.0))

        poles = VGroup(*[utility_pole(h=2.6).shift(RIGHT * x + UP * GY)
                         for x in (-4.9, -2.6, -0.3, 2.0)])
        feeder_pts = [np.array([-6.4, FY, 0])] + \
            [p.get_top() + DOWN * 0.32 for p in poles] + [np.array([7.3, FY, 0])]
        feeder = VMobject(stroke_color=LV, stroke_width=3)
        feeder.set_points_as_corners(feeder_pts)
        flow = DotFlow(feeder.copy(), n=12, rate=0.08, color=LV, radius=0.04)

        # houses: A upstream of the recloser, B on the main, C–D on a fused lateral
        hA = house_glyph(0.66).move_to([-3.9, GY + 0.28, 0])
        hB = house_glyph(0.66).move_to([3.6, GY + 0.28, 0])
        hC = house_glyph(0.66).move_to([5.2, GY + 0.28, 0])
        hD = house_glyph(0.66).move_to([6.6, GY + 0.28, 0])
        houses = VGroup(hA, hB, hC, hD)
        for h in houses:
            h.window.set_fill(opacity=0.85)
        drops = VGroup(*[
            Line([x, FY, 0], [x, GY + 0.62, 0], stroke_color=GRID_DIM, stroke_width=1.6)
            for x in (-3.9, 3.6)
        ])
        lat_x = 4.55
        lateral = VMobject(stroke_color=LV, stroke_width=2.2)
        lateral.set_points_as_corners([[lat_x, FY, 0], [lat_x, FY - 0.5, 0],
                                       [6.6, FY - 0.5, 0]])
        ldrops = VGroup(*[Line([x, FY - 0.5, 0], [x, GY + 0.62, 0],
                               stroke_color=GRID_DIM, stroke_width=1.6)
                          for x in (5.2, 6.6)])

        self.add(ground, station)
        self.play(Create(feeder, run_time=1.6),
                  LaggedStart(*[FadeIn(p) for p in poles], lag_ratio=0.15,
                              run_time=1.4))
        self.add(flow)
        self.play(FadeIn(houses), FadeIn(drops), Create(lateral), FadeIn(ldrops),
                  run_time=1.2)
        lv_tag = chip("4 kV feeder", LV, 20).move_to([-5.6, 0.55, 0])
        self.play(FadeIn(lv_tag), run_time=0.6)

        # hazards
        tree = tree_glyph(1.1).move_to([-1.5, FY + 0.72, 0])
        kite = kite_glyph().move_to([0.9, FY + 3.05, 0])
        sq = squirrel_glyph().scale(0.9)
        sq.move_to(poles[3].get_top() + UP * 0.06 + LEFT * 0.25)
        self.play(FadeIn(tree), FadeIn(kite), FadeIn(sq), run_time=1.0)
        q = q_chip("should a one-second fault mean a four-hour blackout?")
        q.to_edge(UP, buff=0.45)
        self.play(Write(q[0], run_time=1.2), Create(q[1], run_time=0.6))

        # ------------------------------------------------ shot 2 · [9:26]
        self.sync(11)
        fault_x = -1.42
        branch = Line([fault_x - 0.5, FY + 1.0, 0], [fault_x + 0.1, FY + 0.05, 0],
                      stroke_color=ManimColor("#8a6a4f"), stroke_width=3.6)
        self.play(branch.animate.shift(DOWN * 0.28), run_time=0.9,
                  rate_func=rush_into)
        ft = FrameTick()
        arc = always_redraw(lambda: electric_arc(
            [fault_x, FY, 0], branch.get_end() + UP * 0.02, seed=ft()))
        self.add(arc)
        watch = chip("fault lifetime: ~1 s", SOFT_YELLOW, 18).move_to([-1.4, 1.65, 0])
        self.play(FadeIn(watch), run_time=0.5)
        self.wait(0.9)
        self.remove(arc)
        self.play(branch.animate.shift(DOWN * 1.6).rotate(-0.7).set_opacity(0),
                  run_time=1.1, rate_func=rush_into)
        self.remove(branch)
        heal = label("most faults clear themselves", 21, INK).move_to([-1.4, 1.05, 0])
        self.play(FadeIn(heal), run_time=0.8)
        self.wait(1.6)

        # ------------------------------------------------ shot 3 · [9:38] recloser
        self.sync(23)
        rec = recloser().scale(0.95)
        rec.move_to(poles[1].get_top() + DOWN * 1.15 + RIGHT * 0.42)
        r_leads = VGroup(
            Line(rec.get_top() + LEFT * 0.15, [-2.75, FY, 0], stroke_color=LV,
                 stroke_width=1.8),
            Line(rec.get_top() + RIGHT * 0.15, [-2.3, FY, 0], stroke_color=LV,
                 stroke_width=1.8),
        )
        r_name = label("recloser", 21, INK).next_to(rec, RIGHT, buff=0.3)
        self.play(FadeOut(heal), FadeOut(watch), FadeIn(rec), Create(r_leads[0]),
                  Create(r_leads[1]), FadeIn(r_name), run_time=1.3)

        seq_y = 2.1
        seq = VGroup()

        def stamp(txt, color, extra=0.0):
            c = state_chip(txt, color)
            c.next_to(seq, RIGHT, buff=0.18) if len(seq) else c.move_to([-6.3, seq_y, 0], aligned_edge=LEFT)
            seq.add(c)
            self.play(FadeIn(c, scale=1.2), run_time=0.4 + extra)
            return c

        # temporary fault: trip → wait → reclose, lights blink
        branch2 = Line([fault_x - 0.5, FY + 0.72, 0], [fault_x + 0.1, FY - 0.02, 0],
                       stroke_color=ManimColor("#8a6a4f"), stroke_width=3.6)
        ft2 = FrameTick()
        arc2 = always_redraw(lambda: electric_arc(
            [fault_x, FY, 0], branch2.get_end() + UP * 0.02, seed=ft2()))
        self.play(FadeIn(branch2), run_time=0.4)
        self.add(arc2)
        stamp("TRIP  (fast)", DANGER)
        downstream = VGroup(*[m for m in (hB, hC, hD)])
        dead_seg = VMobject(stroke_color=GRID_DIM, stroke_width=3)
        dead_seg.set_points_as_corners([p for p in feeder_pts if p[0] >= -2.6])
        self.remove(arc2)
        self.play(FadeIn(dead_seg), flow.animate.set_opacity(0),
                  *[h.window.animate.set_fill(opacity=0.06) for h in downstream],
                  branch2.animate.shift(DOWN * 1.4).set_opacity(0), run_time=0.7)
        self.remove(branch2)
        wait_c = stamp("wait 2 s …", INK_DIM, extra=0.8)
        stamp("RECLOSE ✓", SAFE_GREEN)
        self.play(FadeOut(dead_seg), flow.animate.set_opacity(1),
                  *[h.window.animate.set_fill(opacity=0.85) for h in downstream],
                  run_time=0.6)
        blink = label("your lights blink instead of dying", 20, INK)
        blink.move_to([2.4, 1.35, 0])
        pct = chip("~80 % of faults: gone on retry", SAFE_GREEN, 18)
        pct.move_to([2.4, 0.82, 0])
        self.play(FadeIn(blink), FadeIn(pct), run_time=0.9)
        self.wait(1.2)

        # ------------------------------------------------ shot 4 · [9:54] lockout
        self.sync(39)
        self.play(FadeOut(blink), FadeOut(pct), seq.animate.set_opacity(0.35),
                  run_time=0.6)
        seq2 = VGroup()

        def stamp2(txt, color, extra=0.0):
            c = state_chip(txt, color)
            c.next_to(seq2, RIGHT, buff=0.18) if len(seq2) else c.move_to(
                [-6.3, seq_y - 0.62, 0], aligned_edge=LEFT)
            seq2.add(c)
            self.play(FadeIn(c, scale=1.15), run_time=0.32 + extra)
            return c

        branch3 = Line([fault_x - 0.5, FY + 0.72, 0], [fault_x + 0.1, FY - 0.02, 0],
                       stroke_color=ManimColor("#8a6a4f"), stroke_width=3.6)
        self.play(FadeIn(branch3), run_time=0.35)  # this one is stuck
        dead_seg2 = dead_seg.copy()
        for txt, col in (("TRIP", DANGER), ("RECLOSE", INK_DIM), ("TRIP", DANGER),
                         ("RECLOSE", INK_DIM), ("TRIP", DANGER)):
            stamp2(txt, col)
        lock = stamp2("LOCKOUT", SOFT_YELLOW, extra=0.2)
        self.play(FadeIn(dead_seg2), flow.animate.set_opacity(0),
                  *[h.window.animate.set_fill(opacity=0.06) for h in downstream],
                  run_time=0.7)
        upstream_t = label("upstream keeps power", 18, SAFE_GREEN)
        upstream_t.next_to(hA, UP, buff=0.9)
        self.play(Indicate(hA.window, color=SOFT_YELLOW), FadeIn(upstream_t),
                  run_time=0.9)
        self.wait(1.0)

        # ------------------------------------------------ shot 5 · [10:03] fused cutout
        self.sync(48)
        cut = fused_cutout(0.7).scale(0.95)
        delta = np.array([lat_x, FY - 0.02, 0]) - cut.tip_pt
        cut.shift(delta)
        hinge_live = cut.hinge_pt + delta
        self.play(FadeOut(upstream_t), FadeOut(branch3), FadeOut(dead_seg2),
                  flow.animate.set_opacity(1),
                  *[h.window.animate.set_fill(opacity=0.85) for h in downstream],
                  seq2.animate.set_opacity(0.0), seq.animate.set_opacity(0.0),
                  FadeOut(q), run_time=0.9)
        self.remove(seq, seq2)
        self.play(self.frame.animate.set(height=5.0).move_to([4.4, -1.1, 0]),
                  FadeIn(cut), run_time=1.5)
        c_name = self.fit(label("fused cutout", 22, INK))
        c_name.move_to(self.frame.get_center() + UP * 1.6 + LEFT * 1.3)
        self.play(FadeIn(c_name), run_time=0.6)

        # fault on the lateral: element melts, tube drops open and dangles
        flt = Flash([5.6, FY - 0.5, 0], color=LIGHTNING_Y, flash_radius=0.4,
                    num_lines=10)
        self.play(flt, run_time=0.5)
        self.play(cut.element.animate.set_stroke(WHITE, width=4), run_time=0.7)
        self.play(FadeOut(cut.element, run_time=0.3),
                  Flash(hinge_live + UP * 0.3, color=LIGHTNING_Y, flash_radius=0.35))
        self.play(Rotate(cut.tube, angle=-125 * DEGREES, about_point=hinge_live),
                  *[h.window.animate.set_fill(opacity=0.06) for h in (hC, hD)],
                  lateral.animate.set_stroke(GRID_DIM), run_time=1.3,
                  rate_func=rush_into)
        dangle = self.fit(label("hanging open — a flag you can spot from the road",
                                19, SOFT_YELLOW))
        dangle.move_to(self.frame.get_center() + DOWN * 1.85 + LEFT * 0.3)
        b_ok = self.fit(label("main feeder: still on", 18, SAFE_GREEN))
        b_ok.next_to(hB, UP, buff=0.5)
        self.play(FadeIn(dangle), FadeIn(b_ok), Indicate(hB.window, color=SOFT_YELLOW),
                  run_time=1.0)
        self.wait(1.6)

        # ------------------------------------------------ shot 6 · [10:16] coordination
        self.sync(61)
        self.play(self.frame.animate.set(height=config.frame_height).move_to(ORIGIN),
                  FadeOut(c_name), FadeOut(dangle), FadeOut(b_ok), run_time=1.4)
        o = np.array([-6.4, 1.0, 0])
        axx = Arrow(o, o + RIGHT * 3.4, buff=0, stroke_width=2, tip_length=0.14,
                    color=INK_DIM)
        axy = Arrow(o, o + UP * 2.2, buff=0, stroke_width=2, tip_length=0.14,
                    color=INK_DIM)
        xt = label("fault current →", 15).next_to(axx, DOWN, buff=0.06).align_to(axx, RIGHT)
        yt = label("time to act ↑", 15).rotate(PI / 2).next_to(axy, LEFT, buff=0.06)

        def tcc(k, col):
            return ParametricFunction(
                lambda t: o + RIGHT * (0.35 + 2.75 * t) + UP * (0.25 + k / (0.35 + 2.4 * t)),
                t_range=[0, 1], stroke_color=col, stroke_width=2.6)
        c_fast = tcc(0.28, SAFE_GREEN)
        c_fuse = tcc(0.75, SOFT_YELLOW)
        c_slow = tcc(1.5, INK_DIM)
        t1 = label("recloser fast", 15, SAFE_GREEN).move_to(o + RIGHT * 4.05 + UP * 0.42)
        t2 = label("fuse melts", 15, SOFT_YELLOW).move_to(o + RIGHT * 4.0 + UP * 0.85)
        t3 = label("recloser slow", 15, INK_DIM).move_to(o + RIGHT * 4.05 + UP * 1.35)
        cor = label("choreography: fast trip spares the fuse; a stuck fault melts only its own",
                    18, INK).move_to([0.3, 3.15, 0])
        self.play(GrowArrow(axx), GrowArrow(axy), FadeIn(xt), FadeIn(yt),
                  run_time=0.9)
        self.play(Create(c_fast), Create(c_fuse), Create(c_slow), run_time=1.8)
        self.play(FadeIn(t1), FadeIn(t2), FadeIn(t3), FadeIn(cor), run_time=1.0)
        self.wait(2.4)

        # ------------------------------------------------ shot 7 · [10:27]
        self.sync(72)
        wi = self.whatif_in("one squirrel ≠ a whole city")
        sq2 = squirrel_glyph().scale(1.6).move_to([0.4, 1.4, 0])
        self.play(FadeIn(sq2, scale=0.8),
                  *[h.window.animate.set_fill(opacity=0.06) for h in houses],
                  flow.animate.set_opacity(0.15), run_time=0.9)
        self.sync(73.9)
        self.play(FadeOut(wi), run_time=0.7)
        self.wait(0.4)

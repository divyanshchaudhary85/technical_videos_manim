"""S11 · Outro — one step left (11:20–11:40). Scene t = video t − 680 s.

The gray can on the pole outside your window: 4 kV → 120/240 V,
a story for another video. End card.

    manim render -qh s11_outro.py Outro
"""

from manim import *

from pj_style import *
from pj_assets import (DotFlow, SingleLine, utility_pole, can_transformer,
                       house_glyph)

DUR = 20.0


class Outro(PJScene):
    def construct(self):
        # ------------------------------------------------ shot 1 · [11:20]
        ground = Line(LEFT * 7.4, RIGHT * 7.4, stroke_color=GRID_DIM,
                      stroke_width=2).shift(DOWN * 2.5)
        pole = utility_pole(h=3.4).shift(LEFT * 2.4 + DOWN * 2.5)
        can = can_transformer().scale(1.1)
        can.move_to(pole.get_top() + DOWN * 1.1 + RIGHT * 0.42)
        house = house_glyph(1.9, color=INK_DIM).move_to([3.6, -1.55, 0])
        feeder_y = pole.get_top()[1] - 0.28
        feeder = Line(LEFT * 7.4 + UP * feeder_y, [-2.4, feeder_y, 0],
                      stroke_color=LV, stroke_width=2.8)
        drop_in = Line([-2.4, feeder_y, 0], can.get_top() + UP * 0.02,
                       stroke_color=LV, stroke_width=2)
        service = VMobject(stroke_color=ManimColor("#E8DCC0"), stroke_width=2.2)
        service.set_points_smoothly([can.get_right() + RIGHT * 0.02,
                                     [0.9, -0.4, 0],
                                     house.get_corner(UL) + UP * 0.05 + RIGHT * 0.3])
        self.add(ground)
        flow = DotFlow(feeder.copy(), n=6, rate=0.12, color=LV, radius=0.038)
        self.play(Create(feeder), FadeIn(pole), FadeIn(can, shift=DOWN * 0.15),
                  Create(drop_in), FadeIn(house), run_time=1.8)
        self.add(flow)
        v_chip = chip("4,000 V  →  120 / 240 V", SOFT_YELLOW, 22)
        v_chip.next_to(can, UP, buff=0.9).shift(RIGHT * 0.6)
        self.play(Create(service), FadeIn(v_chip, shift=UP * 0.1), run_time=1.4)
        self.play(house.window.animate.set_fill(opacity=0.9), run_time=0.8)

        # ------------------------------------------------ shot 2 · [11:29]
        self.sync(9)
        mystery = T("?", font_size=38, color=SOFT_YELLOW).move_to(can.get_center())
        next_t = label("— next time", 22, INK_DIM).next_to(v_chip, DOWN, buff=0.2)
        self.play(FadeIn(mystery, scale=0.6), run_time=0.6)
        self.play(mystery.animate.shift(UP * 1.1).set_opacity(0), FadeIn(next_t),
                  run_time=1.4)

        # ------------------------------------------------ shot 3 · [11:35] end card
        self.sync(15)
        card_title = label("THE JOURNEY:  230 kV  →  YOUR STREET", 30, INK)
        card_title.move_to(UP * 1.1)
        rule = Line(card_title.get_corner(DL) + DOWN * 0.18,
                    card_title.get_corner(DR) + DOWN * 0.18,
                    stroke_color=SOFT_YELLOW, stroke_width=2.4)
        thanks = label("thanks for riding the line", 22, INK_DIM)
        thanks.next_to(rule, DOWN, buff=0.4)
        mini = SingleLine(bus_y=0)
        mini_g = mini.build("full")
        c0 = mini_g.get_center()
        mini_g.scale(0.42).move_to(DOWN * 1.9)
        mini_g.fade(0.5)
        last_dot = Dot(radius=0.05, color=SOFT_YELLOW)
        run_path = VMobject().set_points_as_corners(
            [mini.hv_path.get_start(), mini.hv_path.get_end(),
             mini.lv_path.get_start(), mini.lv_path.get_end()])
        run_path.scale(0.42, about_point=c0).shift(DOWN * 1.9 - c0)
        self.play(
            *[FadeOut(m) for m in (feeder, pole, can, drop_in, service, v_chip,
                                   next_t, flow, ground, house)],
            FadeIn(card_title), Create(rule), FadeIn(mini_g),
            run_time=1.7,
        )
        self.play(FadeIn(thanks),
                  MoveAlongPath(last_dot, run_path, run_time=2.2, rate_func=linear))
        self.play(Flash(run_path.get_end(), color=SOFT_YELLOW, flash_radius=0.3,
                        num_lines=8),
                  FadeOut(last_dot), run_time=0.5)
        self.wait(0.6)
        self.play(*[FadeOut(m) for m in self.mobjects], run_time=0.9)
        self.wait(0.4)

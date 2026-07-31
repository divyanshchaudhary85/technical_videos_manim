"""Developer smoke-test: instantiate every asset once and exercise the flow
machinery. Not part of the video. Render with:

    manim render -ql dev_gallery.py AssetGallery
"""

from manim import *

from pj_style import *
from pj_assets import *


class AssetGallery(PJScene):
    def construct(self):
        # --- row 1: world glyphs -------------------------------------------
        row1 = VGroup(plant_glyph(), house_glyph(), tree_glyph(), truck_glyph(),
                      squirrel_glyph(), kite_glyph(), padlock_glyph(), tag_glyph(),
                      eye_glyph(), lamp_glyph(), person_glyph(), stopwatch_glyph(),
                      ground_symbol(), heat_squiggles()).scale(0.8)
        row1.arrange(RIGHT, buff=0.4).to_edge(UP, buff=0.3)

        # --- row 2: transmission -------------------------------------------
        tower = lattice_tower().scale(0.42)
        ins = insulator_string(12).scale(0.8)
        arr = arrester()
        dis = disconnect().scale(0.8)
        brk = breaker_tank().scale(0.8)
        row2 = VGroup(tower, ins, arr, dis, brk).arrange(RIGHT, buff=0.6)
        row2.next_to(row1, DOWN, buff=0.5)

        # --- row 3: sensing + transformer + distribution -------------------
        ctm = ct_ring()
        ptm = pt_unit()
        dial = meter_dial("A")
        rel = relay_box()
        xf = power_transformer().scale(0.55)
        recl = recloser()
        fc = fused_cutout()
        can = can_transformer()
        cap = capacitor_stack()
        row3 = VGroup(ctm, ptm, dial, rel, xf, recl, fc, can, cap).arrange(RIGHT, buff=0.45)
        row3.next_to(row2, DOWN, buff=0.5)

        self.add(row1, row2, row3)
        self.wait(0.5)

        # cutaway reveals
        unhide(arr.discs)
        unhide(brk.internals)
        unhide(xf.internals)
        xf.oil.set_fill(opacity=0.15)
        self.wait(0.5)

        # --- flow machinery -------------------------------------------------
        self.clear()
        path = Line(LEFT * 6, RIGHT * 6, stroke_color=HV, stroke_width=3)
        flow = DotFlow(path, n=12, rate=0.15)
        core_path = RoundedRectangle(corner_radius=0.2, width=4, height=2)
        core_path.set_stroke(FLUX_PURPLE, 1.5, opacity=0.4)
        flux = FluxDashes(core_path, n=14, rate=lambda t: 0.2 * np.sin(TAU * 0.5 * t))
        tr = ValueTracker(-6)
        bump = traveling_bump(tr, -6, 6, y=2.5)
        arc_tick = FrameTick()
        arc = always_redraw(lambda: electric_arc(LEFT * 2 + DOWN * 2.6, RIGHT * 2 + DOWN * 2.6,
                                                 seed=arc_tick()))
        self.add(path, flow, core_path, flux, bump, arc)
        self.play(tr.animate.set_value(6), run_time=2)
        self.wait(1)

        # --- single-line diagram: both modes --------------------------------
        self.clear()
        sil = SingleLine(bus_y=1.6)
        g1 = sil.build("silhouette")
        full = SingleLine(bus_y=-1.4)
        g2 = full.build("full")
        legend = legend_chips().to_corner(UL, buff=0.3)
        self.add(g1, g2, legend)
        f1 = DotFlow(full.hv_path.shift(DOWN * 0), n=8, rate=0.1, color=HV)
        f2 = DotFlow(full.lv_path, n=8, rate=0.14, color=LV, radius=0.04)
        self.add(f1, f2)
        self.wait(1.5)

        # --- motifs ----------------------------------------------------------
        q = self.show_q("does everything render?")
        eqn = eq(r"P_{\text{loss}} = I^2 R").scale(0.9).move_to(DOWN * 0.1)
        self.play(Write(eqn))
        self.add(glow(eqn, SOFT_YELLOW))
        chip1 = chip("230 kV", HV).next_to(eqn, DOWN)
        self.play(FadeIn(chip1))
        wi = self.whatif_in("nothing renders at all")
        self.play(FadeIn(tick().next_to(chip1, RIGHT)), FadeIn(cross().next_to(chip1, LEFT)))
        self.wait(0.5)
        self.play(FadeOut(wi), FadeOut(q))
        self.wait(0.3)

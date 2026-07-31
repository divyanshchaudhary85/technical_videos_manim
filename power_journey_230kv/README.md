# The Journey from 230,000 Volts to Your Street

A complete production package for a 3Blue1Brown-style animated explainer that
follows electric power from a 230 kV transmission line down to a customer
served at 4 kV — explaining every major piece of equipment on the way: why it
exists, how it works, and what would go wrong without it.

**Runtime** ~11:40 · **Format** 16:9, renders at 1080p60 (or 4K) · **Audience**
curious general viewers + engineering students.

## What's in the package

| File | Deliverable |
|---|---|
| [`NARRATION.md`](NARRATION.md) | Full voiceover script with `[MM:SS]` timestamps, pacing table, and accuracy footnotes |
| [`STORYBOARD.md`](STORYBOARD.md) | Scene-by-scene, shot-by-shot storyboard: visuals, exact on-screen text/equations, narration alignment, Manim implementation notes, global style guide |
| `s01…s11_*.py` | **Working Manim scene code** for all 11 scenes (one file per segment, timed to the script) |
| `pj_style.py` | Shared visual language: palette, typography, glow, question-chip & WITHOUT-IT motifs, narration-sync helper |
| `pj_assets.py` | Device builders (tower, insulator string, arrester, disconnect, breaker, CT/PT, power transformer, recloser, fused cutout…), power-flow/flux animation machinery, and the shared single-line diagram |
| `dev_gallery.py` | Developer smoke-test that instantiates every asset (not part of the video) |
| `render_all.sh` | Renders all 11 scenes in order |
| `assemble_cut.py` | Joins the rendered scenes into one continuous cut by stream copy — no re-encode, no generation loss |
| [`audio/`](audio/) | Narration tooling: parses the script's cues, builds a voice track (scratch TTS **or** your own recordings), generates subtitles, and muxes onto the video — see [`audio/README.md`](audio/README.md) |

## The scenes

| # | File · Scene class | Video window | Segment |
|---|---|---|---|
| S01 | `s01_cold_open.py` · `ColdOpen` | 0:00–0:50 | The paradox: low voltage melts wires (P = VI, P<sub>loss</sub> = I²R) |
| S02 | `s02_roadmap.py` · `Roadmap` | 0:50–1:20 | Single-line journey diagram; color code (red-orange 230 kV / teal 4 kV) |
| S03 | `s03_towers.py` · `TowersAndInsulators` | 1:20–2:40 | Towers, three-phase conductors, insulator strings, shield wires |
| S04 | `s04_arrester.py` · `SurgeArrester` | 2:40–4:00 | MOV stack: insulator at 60 Hz, conductor during a surge; clamping demo |
| S05 | `s05_disconnect.py` · `DisconnectSwitch` | 4:00–5:10 | The visible break; why it must never open under load (the arc) |
| S06 | `s06_breaker.py` · `CircuitBreakerScene` | 5:10–6:40 | Fault → relay trip → arc quenched at a current zero, in 3–5 cycles |
| S07 | `s07_instrument_transformers.py` · `InstrumentTransformers` | 6:40–7:45 | CTs & PTs: senses → brain → muscle (+ the billing meter) |
| S08 | `s08_power_transformer.py` · `PowerTransformerScene` | 7:45–9:15 | Faraday, flux in the core, 57:1 turns, oil & radiators, tap changer |
| S09 | `s09_feeder_protection.py` · `FeederProtection` | 9:15–10:30 | Recloser retry sequence, fused cutouts, protection coordination |
| S10 | `s10_recap.py` · `AssemblyRecap` | 10:30–11:20 | The whole diagram rebuilds; every device lights up as named |
| S11 | `s11_outro.py` · `Outro` | 11:20–11:40 | The pole-top can (4 kV → 120/240 V) teased; end card |

## Rendering

Requires Python ≥ 3.10, Manim Community ≥ 0.19 (see `requirements.txt` for
system packages — Cairo/Pango headers and a small LaTeX install).

```bash
pip install -r requirements.txt

# one scene, fast preview (480p15)
manim render -ql s01_cold_open.py ColdOpen

# one scene, production (1080p60)
manim render -qh s08_power_transformer.py PowerTransformerScene

# everything, in order
./render_all.sh          # 1080p60
./render_all.sh -ql      # fast previews
```

Each file's header comment carries its exact render command. Output lands in
`media/videos/…`. All 11 scenes have been render-verified end to end.

Scene durations are locked to `NARRATION.md`: every `[MM:SS]` cue in the
script appears in the code as `self.sync(t)` (see `PJScene.sync`), so the
animation never drifts from the voiceover — record VO to the script, lay the
rendered scenes back-to-back, and the cues line up.

## Assembling the cut

```bash
python assemble_cut.py                 # all 11 scenes → power_journey_full_1080p.mp4
```

Stream copy, so the joined film is the exact picture the renderer produced.

## Adding narration

```bash
cd audio
python build_narration.py --engine espeak --music \
    --video ../power_journey_full_1080p.mp4 --out ../with_vo.mp4
```

That lands a scratch voice track (plus `narration.srt`) on the cut in one
command. To use a real voice, drop one recording per cue into `vo_takes/` and
run with `--engine files`. Full details in [`audio/README.md`](audio/README.md).

## Editorial notes

- **Color grammar:** everything at 230 kV is `#FF7B54`; everything at 4 kV is
  `#2EC4B6`. Power changes color exactly once — inside the S08 transformer.
- **Per-segment template** (S03–S09): question chip → device reveal → cutaway
  → animated physics beat → 5-second red-vignette "WITHOUT IT" consequence.
- **Deterministic renders:** all arcs/lightning jitter is seeded; renders are
  reproducible frame-for-frame.
- Simplifications are flagged in-narration (single-phase arithmetic in S01,
  CCVT note in S07, single 230→4 kV transformation in S08); details in the
  accuracy footnotes of `NARRATION.md`.
- Audio design notes (music bed, accents, silence beats) live in
  `STORYBOARD.md` §0.5.

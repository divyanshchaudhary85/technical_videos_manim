# technical_videos

3Blue1Brown-style technical explainer videos, built with
[Manim Community](https://www.manim.community/).

## Projects

| Project | Runtime | Description |
|---|---|---|
| [`power_journey_230kv/`](power_journey_230kv/) | ~11:40 | **The Journey from 230,000 Volts to Your Street** — follows electric power from a 230 kV transmission line down to a 4 kV customer, explaining towers & insulators, surge arresters, disconnect switches, circuit breakers, instrument transformers, the power transformer, and feeder protection (recloser + fused cutouts). Full narration script, storyboard, and render-verified Manim code for all 11 scenes. |
| [`state_estimation_ieee14/`](state_estimation_ieee14/) | document | **Understanding Power-System State Estimation Using the IEEE 14-Bus System** — a beginner-friendly educational document (Grade 12 → first-year college) building from power-system fundamentals to a complete weighted-least-squares AC state estimation of the IEEE 14-bus system, with fully worked numerical examples, bad-data detection, practice questions, and a companion Python script that reproduces every number. |

Each project folder is self-contained: narration script (`NARRATION.md`),
storyboard (`STORYBOARD.md`), scene code, shared asset library, and a
`render_all.sh`. See the project README for setup and render commands.

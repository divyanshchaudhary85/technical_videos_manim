# Storyboard — *The Journey from 230,000 Volts to Your Street*

Companion to `NARRATION.md` (same timestamps) and to the Manim scenes in this directory
(one file per segment, `s01…s11`). Every shot below lists: **visuals**, the **exact on-screen
text/equations** (nothing else ever appears on screen), the **narration lines** it accompanies,
and implementation notes keyed to the shared asset library (`pj_assets.py`).

---

## 0 · Global style guide

### 0.1 Palette (single source of truth: `pj_style.py`)

| Token | Hex | Used for |
|---|---|---|
| `BG` | `#0B0E14` | background — near-black with a breath of blue |
| `INK` | `#ECEFF4` | primary text, device outlines in focus |
| `INK_DIM` | `#8A93A6` | secondary labels, de-emphasized outlines |
| `GRID_DIM` | `#2A3140` | ground lines, rulers, inactive diagram parts |
| `HV` | `#FF7B54` | **everything at 230 kV** — conductors, dots, labels |
| `LV` | `#2EC4B6` | **everything at 4 kV** — feeder, dots, labels |
| `BLUE` | `#58C4DD` | neutral electrical accents, measured signals |
| `YELLOW` | `#F7D060` | equations, energy, emphasis |
| `GREEN` | `#7EC96E` | ground/earth, safe states, success ticks |
| `RED` | `#FC6255` | faults, danger, "WITHOUT IT" beats |
| `STEEL` | `#7A8699` | towers, tanks, structures |
| `COPPER` | `#D9935B` | windings |
| `FLUX` | `#C792EA` | magnetic flux lines |
| `LIGHTNING` | `#FFF3A6` | lightning & surge waves |

**Rule of color:** voltage class owns its color for the *entire* video. Power changes color
exactly once, inside the transformer of S08 (and again in the S10/S11 recap at the same spot).

### 0.2 Motion grammar

- **Power flow** = small glowing dots drifting along conductors (`DotFlow` in `pj_assets.py`).
  Dot *speed* is constant; dot *density* encodes current (S01, S08).
- **AC** = traveling sine wave (`ACWave`); **magnetic flux** = dashes looping around the core,
  reversing direction to show alternation (`FluxLoop`).
- **Glow** = 3–4 layered strokes of increasing width and falling opacity (`glow()`); reserved
  for energized conductors and key equations. Dead/de-energized = glow removed, stroke dimmed.
- **Camera**: `MovingCameraScene` everywhere; one move per shot at most — settle, then animate.
- Devices are built from primitive shapes on screen (Create/DrawBorderThenFill), then *morph*
  to cutaway — never hard cuts within a segment.

### 0.3 Recurring motifs (every equipment segment S03–S09)

1. **Question chip** — segment opens with the spoken question typed in italics, top-left,
   with a thin underline that draws itself. Fades once the device appears.
2. **Reveal → cutaway** — device exterior first, then housing opacity drops to reveal internals.
3. **Physics beat** — the one animated mechanism that explains *how it works*.
4. **"WITHOUT IT" card** — ~5 s: red vignette irises in from the frame edges, small caption
   `WITHOUT IT: …` bottom-center, consequence plays out, hard cut back to normal.

### 0.4 Typography

- Labels: sans (Manim default `Text`), 22–30 pt equivalents, `INK`/`INK_DIM`.
- Equations: LaTeX (`MathTex`) in `YELLOW` unless tied to a voltage class.
- Values appear **exactly when spoken**, never before.

### 0.5 Audio design (bed + accents)

- Bed: sparse ambient piano/synth, ~70 bpm, −24 LUFS under narration; swells only at
  S01 [0:26] (vaporize), S06 [6:04] (slow-motion), S10 (assembly).
- Accents: soft "tick" when a label lands; low whoosh on camera moves; filtered white-noise
  crackle for arcs (never harsh); single warm piano note when each recap device lights (S10).
- Silence is allowed: half a beat before every "WITHOUT IT" card.

---

## 1 · Scene-by-scene

Notation: `[m:ss]` = narration cue from `NARRATION.md`. File / class names refer to the
Manim implementation. All scenes 1920×1080 (render `-qh` or `-p -ql` for preview).

---

### S01 · Cold Open — the paradox
**File** `s01_cold_open.py` · **class** `ColdOpen` · **window** 0:00–0:50

| # | Time | Visuals & animation | On-screen text / equations | Narration |
|---|------|---------------------|----------------------------|-----------|
| 1 | 0:00–0:04 | Black. A dim ground line fades in low. Left: small power-plant glyph (box + stack). Right: cluster of tiny house glyphs. A dashed measure line spans between them. | `100 miles` (center, dim) · `100 MW` chip over the city | "Here's a puzzle hiding above your street." |
| 2 | 0:04–0:15 | Camera settles. Equation writes itself top-center, glowing. `V` and `I` briefly scale up/down alternately like a see-saw to show the trade. | `P = V \cdot I` | "A city needs a hundred megawatts… push *hard*, or push *a lot*." |
| 3 | 0:15–0:26 | Choose "a lot": under the equation, values slide in. A bare wire connects plant→city; `DotFlow` floods it with dense HV-colored dots. Second equation writes below, `I^2` boxed. | `2{,}000\ \text{V} \rightarrow 50{,}000\ \text{A}` · `P_{\text{loss}} = I^2 R` | "Try pushing a lot… heat grows with the *square* of the current." |
| 4 | 0:26–0:36 | Numbers substitute into the loss equation. The wire's glow ramps orange→white; it sags, then flashes and breaks apart into drifting particles. Loss bar towers over a tiny "delivered" bar. | `(50{,}000)^2 \times 5\ \Omega = 12.5\ \text{GW}` · bar labels `lost 12.5 GW` / `sent 0.1 GW` | "Fifty thousand amps through five ohms: twelve *billion* watts… it vaporizes." |
| 5 | 0:36–0:46 | Quick rewind (wire reassembles, dimmed). Values morph: voltage up, current down. Dots become sparse and calm. Loss bar collapses to a sliver; a ×13,000 tag stamps down. | `230{,}000\ \text{V} \rightarrow 435\ \text{A}` · `\approx 1\%\ \text{lost}` · `\div 13{,}000` | "Push hard instead… losses collapse *thirteen-thousand-fold*, to one percent." |
| 6 | 0:46–0:50 | Everything fades but the healthy HV wire and `P_loss = I²R` with `I²` still boxed. The wire extends off right edge — match-cut into S02. Small footnote chip, bottom, 60 % opacity. | footnote: `single-phase arithmetic — three-phase shifts constants, not conclusions` | "That's the whole trick… begins at absurd, lethal voltage." |

**Manim notes** — `plant_glyph()`, `house_glyph()`, `DotFlow(rate=)` density switch 18→4 dots;
vaporize = `Flash` + stroke-white + `LaggedStart(FadeOut(shift=random)))` on wire segments;
bars are simple `Rectangle`s with `GrowFromEdge(DOWN)`.

---

### S02 · Roadmap — the route
**File** `s02_roadmap.py` · **class** `Roadmap` · **window** 0:50–1:20

| # | Time | Visuals & animation | On-screen text / equations | Narration |
|---|------|---------------------|----------------------------|-----------|
| 1 | 0:50–0:57 | The S01 wire is re-framed as the start of a horizontal **single-line diagram**. Two small language chips fade in above/below the line, then dissolve. | `high voltage — distance` · `low voltage — people` | "The grid speaks two languages… this video is the translation." |
| 2 | 0:57–1:10 | Journey draws left→right: generator symbol `(G~)` → long HV line (red-orange, glowing, dots flowing) → substation fence bracket containing five dim placeholder silhouettes (arrester, disconnect, breaker, CT/PT, transformer) → title of video fades in above, small. | `230 kV` chip (HV color) · silhouette labels appear only as tick marks · title `THE JOURNEY: 230 kV → YOUR STREET` | "Here's the route… a gauntlet of machines, each one a lesson learned the hard way." |
| 3 | 1:10–1:16 | From the transformer symbol, line continues in teal to a pole glyph, then a house. Legend locks to top-left corner and stays for the whole video's grammar. | `4 kV` chip (teal) · legend: `■ 230 kV  ■ 4 kV` | "Out the far side, at four kilovolts — teal, from here on…" |
| 4 | 1:16–1:20 | Camera drifts right along the diagram; each silhouette pulses once, left to right, like runway lights. Dots flow the full length, switching color at the transformer. | — | "Let's walk it… device by device." |

**Manim notes** — the diagram is built by `SingleLine.build()` (shared with S10 so the recap
matches exactly); silhouettes at 35 % opacity; color handoff via two abutting `DotFlow`s.

---

### S03 · Towers, Conductors & Insulator Strings
**File** `s03_towers.py` · **class** `TowersAndInsulators` · **window** 1:20–2:40

| # | Time | Visuals & animation | On-screen text / equations | Narration |
|---|------|---------------------|----------------------------|-----------|
| 1 | 1:20–1:27 | Question chip types. Ground line; a lattice tower **draws itself** upward (legs → bracing → arms → peaks). Height bracket on the left. Three HV conductors + catenary sag fade in; two thin wires at the peaks. | Q-chip: *why 40 m of steel for three wires?* · `≈ 40 m` | "Start with the line itself. Why forty meters of steel…" |
| 2 | 1:27–1:41 | Soft radial halo around a conductor = the insulating air. Clearance arrows: conductor→ground. Tiny truck and tree glyphs pass beneath, comfortably clear. | `the insulation is air` · `clearance ≈ 8 m+` | "Because the insulation… is air… Height isn't vanity; it *is* the safety system." |
| 3 | 1:41–1:51 | Camera pushes to the three conductors; beside each, small sine waves animate, offset 120°; conductors pulse subtly in rhythm (A, B, C). | `A` `B` `C` · `60 Hz` · `120°` between waves | "Three conductors… three sine waves at sixty hertz, each a third of a beat behind." |
| 4 | 1:51–2:08 | Camera to a cross-arm. **Insulator string** builds disc by disc (14 discs). The 230 kV at the conductor end "pours" up the chain as fading kV tags on each disc; tower end reads 0. | `230 kV ÷ 14 discs ≈ 16 kV each` · `0 V (steel)` | "…hangs from a chain of glass discs… the voltage divides safely down the chain." |
| 5 | 2:08–2:15 | Rain streaks fall. A blue trace tries to creep along the disc profile — the rippled path is traced, visibly long and winding, then the trace gives up (fizzles). | `surface path ≈ 3× longer` | "The ripples? They stretch the surface path — rain can't paint a shortcut." |
| 6 | 2:15–2:28 | Camera up to the peaks. Shield wires highlight. A lightning bolt strikes one; a bright pulse runs along the shield wire and **down the tower legs** into ground hatching. | `shield wires — 0 V, grounded` | "The two thin wires at the very top carry no power at all… drain down the tower legs into the earth." |
| 7 | 2:28–2:37 | **WITHOUT IT.** Shield wires ghost out. Second bolt hits a phase conductor directly: a white-yellow surge wave bulges and races along the conductor toward frame right; red vignette irises in. | `WITHOUT THEM: a 1,000,000 V wave, heading for the substation` | "Without them, a direct hit drops a *million-volt* wave onto a phase wire…" |
| 8 | 2:37–2:40 | The racing wave **freezes** at the right edge of frame. Beat of silence. | — | "Hold that thought." |

**Manim notes** — `lattice_tower()` returns tower with `.peaks`, `.arms`, `.legs` handles;
insulator = `insulator_string(n=14)`; the surge pulse = gaussian bump laid on the conductor
path, animated by a `ValueTracker`; freeze = simply stop the tracker. Bolt = `lightning_bolt()`.

---

### S04 · Surge Arrester — the gatekeeper
**File** `s04_arrester.py` · **class** `SurgeArrester` · **window** 2:40–4:00

| # | Time | Visuals & animation | On-screen text / equations | Narration |
|---|------|---------------------|----------------------------|-----------|
| 1 | 2:40–2:48 | Substation fence + gate glyphs slide in from the right; the frozen S03 wave un-freezes and glides to the gate. On a pedestal just inside: a ribbed column, line in at top, thick strap to ground at bottom. Q-chip. | Q-chip: *what meets that wave at the gate?* · `surge arrester` | "So what meets that wave at the gate? The first machine inside the fence…" |
| 2 | 2:48–2:58 | **Cutaway** — housing turns translucent; inside, a neat stack of discs between top terminal and ground strap. Discs shimmer slightly. | `zinc-oxide discs (MOV)` | "From outside, a ribbed column doing nothing. Inside: a stack of zinc-oxide discs…" |
| 3 | 2:58–3:13 | Right half: V–I characteristic draws — nearly vertical rise, sharp knee, nearly flat top. Two operating dots: one far down the steep branch (trickle dots through the stack, slow), one out on the flat branch. | axes `I →` `V ↑` · `normal: ~2 mA` · `surge: 10,000+ A` · `same voltage!` | "At normal voltage, the stack is an insulator… resistance collapses a *million-fold*." |
| 4 | 3:13–3:31 | Main event, left half: bus voltage sine scrolls; a steep impulse rides in on it. Dashed lines: protective level, and higher, the equipment limit. As the spike crosses the threshold the stack **ignites** (glow), fat dots dump down the ground strap, and the spike's tip is clipped flat at the protective level; a ghost of the unclamped spike continues faintly past the equipment line. | `protective level ≈ 500 kV` · `equipment limit (BIL) 900 kV` · ghost label `without arrester` | "Watch it work… the arrester wakes, swallows tens of thousands of amps, and clamps the line at a level the equipment survives." |
| 5 | 3:31–3:43 | Spike passes; ground-strap dots thin to nothing; stack glow fades; sine cruises on. A small valve glyph winks beside the arrester. | `…and it reseals` | "The surge drains into the ground grid… seals itself shut… a pressure-relief valve — for electricity." |
| 6 | 3:43–3:51 | Wide mini-diagram: gate arrester + a second arrester pulsing beside a dim transformer silhouette further down the bus. | `and again at the transformer` | "It guards the gate, and again the transformer we'll meet soon…" |
| 7 | 3:51–4:00 | **WITHOUT IT.** Replay of shot 4 with the arrester ghosted: the spike sails past the equipment line; the transformer silhouette cracks (jagged fracture line), red vignette. Cut clean. | `WITHOUT IT: insulation punctures in a microsecond` | "Without it: one punctured winding… dies… in a microsecond." |

**Manim notes** — `arrester(cutaway=…)` with `.discs`, `.ground_strap`; V-I curve is a
`ParametricFunction` (piecewise power-law); clamped spike = `always_redraw` graph of
`min(surge(t), level)` with the ghost drawn from `surge(t)` at low opacity.

---

### S05 · Disconnect Switch — the break you can see
**File** `s05_disconnect.py` · **class** `DisconnectSwitch` · **window** 4:00–5:10

| # | Time | Visuals & animation | On-screen text / equations | Narration |
|---|------|---------------------|----------------------------|-----------|
| 1 | 4:00–4:11 | Next pedestal: two insulator posts, a horizontal blade bridging them, bus entering/leaving. A hard-hat human silhouette stands well apart, static. Q-chip. | Q-chip: *what convinces a crew it's dead?* | "The next device exists for a reason that's almost… psychological…" |
| 2 | 4:11–4:18 | A status-lamp glyph and a code-line glyph appear… and are struck through. An eye glyph remains. | `lamp ✗` `software ✗` `eyes ✓` | "Not a status light. Not software. A gap of open air, seen with their own eyes." |
| 3 | 4:18–4:32 | The blade rotates open ~60° about its hinge (no current flowing — dots absent). The air gap glows faintly; a bracket measures it. Padlock + tag glyphs clip onto the base. | `visible break` · `locked · tagged` | "That's the disconnect switch… Crews lock it, tag it — and only then reach in." |
| 4 | 4:32–4:49 | Caption bar first: this is the *mistake*. Reset closed; dense dots flow (load current). Blade begins opening **with current on**: a jagged, flickering arc bridges hinge-jaw to blade tip, stretching and writhing as the gap widens; heat shimmer; red vignette rises. Dots never stop flowing. | caption `what must NEVER happen` · `arc: thousands of °C` · `current does not stop` | "But it cannot *stop* anything… an arc at thousands of degrees, stretching and wandering as the blade swings." |
| 5 | 4:49–5:02 | Clean reset. Two-step ritual plays as a mini sequence, numbered: ① a breaker glyph up-line opens — dots halt; ② the disconnect swings open in silence — no arc. Green tick. | `① breaker interrupts` · `② disconnect opens` ✓ | "So the ritual is strict: the breaker interrupts *first*… turning 'probably safe' into safety you can *see*." |
| 6 | 5:02–5:10 | **WITHOUT IT.** The blade ghosts out; only the lamp glyph is left beside the crew silhouette, flickering ambiguously; red vignette breathes once. | `WITHOUT IT: safety = trusting a lamp` | "Without it, every repair is an act of faith in an indicator lamp." |

**Manim notes** — `disconnect(angle=ValueTracker)`; the arc is `always_redraw(jagged_arc(p1(θ), p2))`
with per-frame jitter seeded from an integer frame counter (deterministic renders);
the safety sequence reuses `sld_breaker()` from the single-line symbol set.

---

### S06 · Circuit Breaker — clearing the fault
**File** `s06_breaker.py` · **class** `CircuitBreakerScene` · **window** 5:10–6:40

| # | Time | Visuals & animation | On-screen text / equations | Narration |
|---|------|---------------------|----------------------------|-----------|
| 1 | 5:10–5:21 | A span of HV bus. A branch glyph drifts down, touches → blinding mini-arc at the contact point. Q-chip flickers in with the fault. | Q-chip: *then what does the stopping?* · `FAULT` tag | "Then what does the stopping? Suppose the worst… A short circuit — a *fault*." |
| 2 | 5:21–5:37 | Oscilloscope panel (center): calm sine suddenly explodes ~15× amplitude with offset first peaks (asymmetric, decaying to symmetric — real fault waveshape). Below: an `I²t` thermometer bar fills red; a winding glyph shudders. | `load 400 A → fault 15,000 A` · `heat ∝ I²t` | "Current explodes twenty-fold… conductors cook, windings get wrenched by magnetic force…" |
| 3 | 5:37–5:51 | Protection chain assembles under the bus: a small ring on the conductor (tag: *next segment*) → relay box → dashed trip wire → breaker. A cycle ruler `0·1·2·3·4·5` appears. At cycle 1 the relay pings; a trip pulse travels the dashed wire. | `relay — the brain` · ring tag `sensor (next segment)` · ruler `cycles at 60 Hz` · `t = 1 cycle: detect` | "The relay — watching through sensors we'll meet next — recognizes the fault within one cycle… fires the trip coil." |
| 4 | 5:51–6:04 | Breaker cutaway: tank, fixed + moving contact, charged spring coil. Spring releases — contacts fly apart; a bright arc bridges them; on the scope, current keeps flowing. | `contacts open — current continues` | "Springs hurl the breaker's contacts apart. But the current doesn't stop — it leaps the gap as an *arc*." |
| 5 | 6:04–6:27 | **Centerpiece.** Time dilates (label). Scope zooms to the wave approaching zero. At the crossing, the arc thins and dies. Split mini-graph: gap dielectric strength (green, rising steeply as vacuum/SF₆ floods in — hatch fills the gap) vs recovery voltage (orange, rebounding slower). Green stays on top → the arc never re-lights. Time resnaps. | `slow motion ×100` · `current zero: 120×/s` · race labels `gap strength` / `returning voltage` · `arc cannot restrike ✓` | "The trick is patience… at a zero crossing, the arc goes out *on its own*… rebuilding insulating strength faster than the voltage rebounds. The gap wins the race." |
| 6 | 6:27–6:33 | Cycle ruler completes: bracket over ~4 cycles. Downstream bus dims (de-energized); the branch drops away harmlessly. | `fault → cleared: 3–5 cycles  (< 0.1 s)` | "Fault to clearance: three to five cycles. Under a tenth of a second." |
| 7 | 6:33–6:40 | **WITHOUT IT.** Ghost the breaker: scope keeps raging; the span glows and sags; a tiny network inset shows neighbors tripping red one by one. Vignette. | `WITHOUT IT: faults spread` | "Without it, faults burn until something falls: wires down, fires… blackouts that spread." |

**Manim notes** — fault waveform: `i(t)=I_pk[sin(ωt+φ)−e^{−t/τ}sinφ]` via `always_redraw`
scrolling `FunctionGraph`; the dielectric race: two `ParametricFunction`s on a mini-axes;
time-dilation = tracker rate change, not frame-rate tricks. `breaker(cutaway=True)` provides
`.moving_contact`, `.gap`.

---

### S07 · Instrument Transformers — the senses
**File** `s07_instrument_transformers.py` · **class** `InstrumentTransformers` · **window** 6:40–7:45

| # | Time | Visuals & animation | On-screen text / equations | Narration |
|---|------|---------------------|----------------------------|-----------|
| 1 | 6:40–6:50 | Rewind flourish to S06's mystery ring; a `?` hangs on it. Q-chip. | Q-chip: *how do you take the pulse of a wire you can't touch?* | "But that relay was *watching* the line. How?…" |
| 2 | 6:50–6:57 | Under the fat HV conductor, a miniature copy of its sine appears, perfectly in step — the "scale model" idea, literal. | `a scale model of the current` | "You don't. You measure a scale model of it." |
| 3 | 6:57–7:12 | **CT build:** ring core drawn around the conductor (conductor passes once); a secondary winding loops the ring, wire leads to an ammeter dial. Two locked waveforms: big HV sine (1200 A), small blue sine (5 A) — same phase, same shape. Ratio chip stamps. | `current transformer (CT)` · `1200 A : 5 A` · dial `A` | "A current transformer is a ring of steel around the conductor… twelve hundred amps become five faithful amps… safe to handle." |
| 4 | 7:12–7:24 | **PT build** beside it: slender coil from bus to ground, small secondary to a voltmeter dial; above it, a small capacitor-stack glyph nods to the CCVT. Locked waveform pair again. | `potential transformer (PT)` · `230,000 V : 115 V` · `(capacitive divider first, at this voltage)` · dial `V` | "A potential transformer scales *voltage* the same way… usually with a capacitive divider doing the first big step." |
| 5 | 7:24–7:33 | The trio diagram snaps together: CT+PT icons → relay box → breaker glyph; a second dashed branch from the sensors to a meter dial. | `senses → brain → muscle` · `kWh` | "So: these are the senses. Relays, the brain. The breaker, the muscle. And the billing meter reads the very same signals." |
| 6 | 7:33–7:45 | **WITHOUT IT.** A blindfold band drops over the little substation icon; on the scope a fault flares — and nothing trips; the kWh dial spins to `– – –`. Vignette; cut. | `WITHOUT THEM: the station is blind` | "Without them, the station is blind… nobody can meter a megawatt they can't measure." |

**Manim notes** — CT ring = two concentric circles + winding arcs (`ct_ring()`); locked
waveforms are one `ACWave` sampled twice at different amplitudes so phase-lock is guaranteed.

---

### S08 · Power Transformer — the heart
**File** `s08_power_transformer.py` · **class** `PowerTransformerScene` · **window** 7:45–9:15

| # | Time | Visuals & animation | On-screen text / equations | Narration |
|---|------|---------------------|----------------------------|-----------|
| 1 | 7:45–7:57 | The yard's biggest object: tank, tall HV bushings left, short LV bushings right, radiator bank. Q-chip. Faint 120 Hz hum lines radiate once. | Q-chip: *230,000 → 4,000 volts, with almost no moving parts?* · `the heart of the station` | "And now the heart of the station… with almost no moving parts?" |
| 2 | 7:57–8:09 | **Cutaway.** Tank fades to outline: a steel core (closed rectangular loop) remains. Primary coil (HV color) wraps the left limb; an AC source sine ticks beside it. Flux dashes flow around the core loop — and **reverse direction** rhythmically. | `Faraday: changing flux → voltage` · `60 Hz` chip | "With a loop of steel, and Faraday's law… the steel core traps and guides that field around a loop." |
| 3 | 8:09–8:22 | Secondary coil (teal) wraps the right limb; as flux passes, a sine blooms on it too. Each turn on both coils briefly sparkles with the same tiny tag. | `same flux → same volts per turn` · per-turn tag `40 V` | "Wrap a *second* coil on the same core… every turn of wire, on either coil, feels the *same* volts-per-turn. Voltage simply… counts turns." |
| 4 | 8:22–8:33 | The ratio equation assembles from the coils themselves (turn counts fly out of the windings into the fraction). | `\dfrac{V_p}{V_s}=\dfrac{N_p}{N_s}` · `\dfrac{230\,\text{kV}}{4\,\text{kV}} = \dfrac{5750}{100}` · chip `4.16 kV nominal` | "Fifty-seven turns up here for every one down there: two hundred thirty kilovolts in, four kilovolts out. Four-point-one-six, if we're being proper." |
| 5 | 8:33–8:42 | Power-balance beat: a `100 MW` chip floats across the transformer unchanged; on the HV side sparse dots; on the LV side the same power as a **dense** torrent of teal dots. | `V ÷ 57 ⟹ I × 57` · `435 A → 25,000 A` | "Power, though, is conserved almost perfectly — divide voltage by fifty-seven… and current *multiplies* by fifty-seven." |
| 6 | 8:42–8:57 | The tank outline refills with translucent oil. Convection loop: warm dots rise off the windings, exit the top pipe, descend through radiator fins (comb) shedding wavy heat marks, return cool at the bottom. Loop runs continuously. | `mineral oil: insulation + coolant` · `~1 % loss = megawatt-scale heat` | "Even the lost sliver is a building-sized heater… hot oil rises, sheds heat through the radiator fins, sinks back cold… the transformer breathes." |
| 7 | 8:57–9:07 | Zoom to the top of the HV winding: its last turns have tap nodes; a selector arm clicks across them. A voltmeter needle beside the LV bushing wobbles with a small day/night load curve inset, and the taps keep pulling it back to center. | `on-load tap changer` · `±10 % in fine steps` · dial `4.00 kV` | "And the one moving part — the tap changer… It's why your lamps hold steady all evening." |
| 8 | 9:07–9:15 | Pull back. Honesty chip, bottom. Micro-beat: the oil loop freezes for one second, the temperature needle sweeps red, winding darkens — then restores. (Compressed WITHOUT-IT.) | `real grids step down in stages: 230 → 115 → 12 kV — we jumped once` · flash caption `without oil: minutes` | "One honest footnote: real grids usually step down in stages. We've compressed the journey into one bold hop." |

**Manim notes** — `power_transformer(cutaway=…)` exposes `.core`, `.hv_coil`, `.lv_coil`,
`.fins`, `.tank`; `FluxLoop` = dash group on the core's centerline path whose rate tracker
flips sign at ~1 Hz (slowed 60 Hz); turn-count fly-out uses `TransformFromCopy(coil_turns, tex)`.

---

### S09 · Feeder Protection — recloser & fused cutouts
**File** `s09_feeder_protection.py` · **class** `FeederProtection` · **window** 9:15–10:30

| # | Time | Visuals & animation | On-screen text / equations | Narration |
|---|------|---------------------|----------------------------|-----------|
| 1 | 9:15–9:26 | Wide: station at left; teal feeder hops pole-to-pole toward houses at right. Hazard glyphs populate: overhanging branch, kite, ice chip, a squirrel silhouette on a crossarm. Q-chip. | Q-chip: *should a one-second fault mean a four-hour blackout?* · `4 kV feeder` | "Out the low side — teal now… into a messier world: trees, kites, ice, squirrels." |
| 2 | 9:26–9:38 | Mini-montage on one span: branch touches → arc flash → branch falls away → line intact. A stopwatch chip counts the fault's life. | stopwatch `~1 s` · `most faults clear themselves` | "But most faults out here *fix themselves*… Should a one-second fault mean a four-hour blackout?" |
| 3 | 9:38–9:54 | A recloser (pole-top cylinder) highlights. Fault flashes downstream → recloser opens (downstream dims; houses dark) → dead-time dots tick → recloses → power returns; a house window blinks off/on. Sequence bar logs each state. | sequence bar `TRIP · wait 2 s · RECLOSE ✓` · `~80 % of faults: gone on retry` | "Enter the recloser: a pole-top breaker with a stubborn streak… your lights *blink* instead of dying." |
| 4 | 9:54–10:03 | Same rig, but the branch stays lodged. Sequence bar extends: fast trip, reclose, slower trip, reclose, trip → padlock icon. Downstream stays dark; upstream houses stay lit. | sequence bar `TRIP · RECLOSE · TRIP · RECLOSE · LOCKOUT 🔒` | "Still faulted? It retries, slower… then locks out, isolating that stretch until a crew arrives." |
| 5 | 10:03–10:16 | Zoom to a lateral tap: a fused cutout (tilted tube on a bracket). Fault on the lateral: the silver element inside glows, melts, a puff expels the arc, and the tube **drops open and dangles**. Lateral dark; main feeder still flowing. | `fused cutout` · `melted link → hanging open = visible flag` | "…the fused cutout: a silver link that melts… the holder drops open and dangles — a fault flag a lineman can spot from the road." |
| 6 | 10:16–10:27 | Coordination mini-plot (simplified time-current curves): fuse-melt curve sits between the recloser's fast and delayed curves; two walkthrough dots show: temporary fault → fast trip wins (fuse saved); permanent lateral fault → fuse melts first. | axes `current →` `time ↑` · curves `recloser fast` `fuse` `recloser slow` | "They're choreographed: quick recloser trips spare the fuses… a *permanent* fault melts only its own lateral's fuse." |
| 7 | 10:27–10:30 | **WITHOUT IT.** Split-screen map of the same neighborhood: with protection — one dark block; without — the whole map goes dark behind a squirrel silhouette. Beat. | `one squirrel ≠ a whole city` | "Without them? One squirrel… whole neighborhoods, for hours." |

**Manim notes** — `recloser()`, `fused_cutout(open_=tracker)`; the sequence bar is a
`StateBar` helper (rounded rect per state, stamped left→right); houses = `house_glyph()`
with a `window` submobject whose fill toggles.

---

### S10 · Assembly Recap — the whole journey
**File** `s10_recap.py` · **class** `AssemblyRecap` · **window** 10:30–11:20

One continuous wide shot; the **full single-line diagram** (same builder as S02, now with real
symbols instead of silhouettes) rebuilds as each device is named, left→right. Flow dots run
the whole line, switching HV→LV color at the transformer; each named device gets its
one-note glow pulse. Layout:

`(G~)` — tower ticks — `≋` line (HV) — `[gate: arrester ↧]` — `[disconnect /]` — `[breaker ■]`
— `(CT ○ · PT ⊥ → relay ▭, dashed)` — `[transformer ◎◎]` — `≋` feeder (LV) — `[recloser ■R]`
— `[fuse ▯]` — `(house)`

| # | Time | What lights up | On-screen text | Narration |
|---|------|----------------|----------------|-----------|
| 1 | 10:30–10:34 | Diagram skeleton fades in dim; camera at far left. | title re-appears, small | "So — run the journey once more." |
| 2 | 10:34–10:41 | Source + HV line + flowing dots. | `230 kV` · `P_{loss}=I^2R` ghost | "Power leaves the plant at two hundred thirty kilovolts…" |
| 3 | 10:41–10:49 | Tower ticks + insulator dashes + shield-wire dots glow. | `towers · insulators · shield wires` | "Towers keep the line a safe height of air away…" |
| 4 | 10:49–10:53 | Arrester symbol pulses; a tiny spike glyph gets clipped. | `arrester` | "At the gate, arresters clamp what sneaks through anyway." |
| 5 | 10:53–11:03 | Disconnect blade winks open/closed; breaker square pulses; dashed sensor lines from CT/PT to relay light briefly. | `disconnect` · `breaker` · `CT · PT · relay` | "Disconnects give crews a break they can *see*. Breakers — relays for a brain, instrument transformers for senses…" |
| 6 | 11:03–11:09 | Transformer circles pulse; dot color flips to teal at that node; `57:1` chip. | `230 kV → 4 kV` · `57 : 1` | "The transformer trades two hundred thirty kilovolts down to four… by counting turns." |
| 7 | 11:09–11:15 | Recloser + fuse symbols pulse on the teal side. | `recloser` · `fuse` | "And out on the feeder, reclosers forgive… fuses contain…" |
| 8 | 11:15–11:20 | Camera pulls back to hold the entire lit journey; every box pulses once in order, a runway sweep. | — | "Every box on this diagram is a story that once ended badly." |

---

### S11 · Outro — one step left
**File** `s11_outro.py` · **class** `Outro` · **window** 11:20–11:40

| # | Time | Visuals & animation | On-screen text | Narration |
|---|------|---------------------|----------------|-----------|
| 1 | 11:20–11:29 | Camera glides right past the recap's house to a pole *outside a window*: a small gray can transformer on the pole, teal line in. From the can, a soft warm-white service drop descends to the house; the window lights. | `4,000 V → 120 / 240 V` | "One step remains: the gray can on the pole outside your window…" |
| 2 | 11:29–11:35 | The can pulses once, keeping its secrets; a small `?` floats off it and fades. Scene dims around the lit window. | `— next time` | "It has a few tricks of its own… a story for another video." |
| 3 | 11:35–11:40 | End card: title over the tiny complete journey diagram, one last dot completing the full run and winking out at the house. | `THE JOURNEY: 230 kV → YOUR STREET` · `thanks for riding the line` | "Thanks for riding the line." |

---

## 2 · Continuity checklist

- [ ] HV `#FF7B54` / LV `#2EC4B6` never swapped; single color handoff at the transformer node.
- [ ] Legend chip (S02) style identical wherever voltages are labeled.
- [ ] The S03 frozen surge wave is the *same mobject shape* that re-enters in S04 shot 1.
- [ ] The mystery ring in S06 shot 3 is drawn by the same `ct_ring()` used in S07 shot 3.
- [ ] `SingleLine.build()` renders S02 (silhouette mode) and S10 (full mode) from one layout table.
- [ ] Every equipment segment contains: question chip → reveal → cutaway → physics beat → WITHOUT-IT card.
- [ ] No on-screen string appears before its narration cue; all strings listed above are exhaustive.
- [ ] Safety framing: arcs and faults are always consequences framed as failures — never procedures to imitate; humans always at distance.

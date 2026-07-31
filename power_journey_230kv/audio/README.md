# Audio — getting narration onto the video

The script's `[MM:SS]` cues are the contract: the Manim scenes sync their
animation beats to those exact numbers, so any audio placed at the same
timestamps is locked to the picture. These tools do the placing.

```
narration_cues.py     parses NARRATION.md → 70 timed cues (+ SRT export)
build_narration.py    synthesizes or assembles the track, muxes it onto a video
```

## Quickest path — scratch track (no downloads, no accounts)

```bash
pip install av numpy            # espeak-ng from your package manager
python build_narration.py --engine espeak --music \
    --video ../power_journey_full_1080p.mp4 --out ../with_scratch_vo.mp4
```

Produces `narration.wav`, `narration.srt`, and the muxed video. The voice is
deliberately robotic — this is a **scratch VO**, the standard placeholder used
in animation to review timing before booking a voice actor. Each cue is
auto-fitted to its window, so nothing runs into the next beat.

## Final path — a real voice

Record (or generate) **one audio file per cue** and name each by its timestamp:

```
vo_takes/0_00.wav   vo_takes/0_04.wav   vo_takes/0_15.wav   …
```

`python narration_cues.py` prints every cue with its start time; the naming is
`M_SS`. Sequential names (`000.wav`, `001.wav`, …) work too. Then:

```bash
python build_narration.py --engine files --clips-dir ./vo_takes \
    --video ../power_journey_full_1080p.mp4 --out ../final.mp4
```

Anything PyAV can read is accepted (wav/mp3/m4a/flac). The tool warns when a
take overruns its window so you know where to trim or where to stretch the
animation.

Three ways people fill `vo_takes/`:

| Route | Cost | Notes |
|---|---|---|
| Record yourself | free | A USB mic in a soft room beats any TTS. Read one cue per take; retakes are cheap because cues are independent. |
| Neural TTS API (ElevenLabs, OpenAI, Play.ht) | a few $ | Paste each cue, export per-line. Near-human, and re-generating one line is trivial. |
| Local neural TTS (Piper) | free | `pip install piper-tts`, then `python -m piper.download_voices en_US-lessac-medium`. Far better than espeak; needs a one-time model download (~60 MB). Synthesize per cue and drop the wavs in `vo_takes/`. |

## The music bed

`--music` generates the storyboard's ambient pad procedurally — sine-partial
chords on a slow i–VI–III–VII loop, sitting at −26 dBFS and ducking 7 dB under
speech. It is royalty-free by construction. Swap in a real track by mixing it
yourself, or drop `--music` and add the bed in your editor.

## Editor route (recommended for the final cut)

For anything beyond a rough pass, take the rendered scenes and `narration.srt`
into DaVinci Resolve (free) or similar: the SRT gives you a caption track and a
visual map of every cue, so nudging a line or extending a beat is direct. The
scene files are already in narrative order and their durations match the script
windows exactly.

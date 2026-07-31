"""Build a narration track locked to NARRATION.md, and mux it onto the video.

Two sources of voice:

  --engine espeak   synthesize a *scratch* track offline with espeak-ng.
                    Robotic on purpose — it is a timing reference, the
                    standard "scratch VO" of animation production, not the
                    final voice.

  --engine files    assemble real recordings. Put one audio file per cue in
                    --clips-dir named by its timestamp: `0_00.wav`, `0_04.wav`,
                    … (or `000.wav`, `001.wav` … in cue order). Anything
                    ffmpeg/PyAV can read works — record them yourself, or
                    export per-line from ElevenLabs/OpenAI TTS/Play.ht.

Each cue is placed at exactly its scripted timestamp, so the result is
frame-aligned with the animation, which syncs to the same numbers.

Examples
--------
    # scratch track + subtitles, muxed onto the preview cut
    python build_narration.py --engine espeak \
        --video ../power_journey_full_preview_480p.mp4 --out ../preview_with_vo.mp4

    # final: your own recordings
    python build_narration.py --engine files --clips-dir ./vo_takes \
        --video ../power_journey_full_1080p.mp4 --out ../final.mp4
"""

from __future__ import annotations

import argparse
import subprocess
import sys
import tempfile
import wave
from fractions import Fraction
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from narration_cues import load_cues, to_srt, VIDEO_END  # noqa: E402

SR = 22050          # working sample rate
DUCK_DB = -7.0      # music bed level under speech
BED_DB = -26.0      # music bed level overall


# ---------------------------------------------------------------- wav helpers

def read_wav(path: Path) -> np.ndarray:
    """Read any wav as float32 mono at SR (nearest-neighbour resample)."""
    with wave.open(str(path), "rb") as w:
        n, ch, sw, sr = w.getnframes(), w.getnchannels(), w.getsampwidth(), w.getframerate()
        raw = w.readframes(n)
    dtype = {1: np.uint8, 2: np.int16, 4: np.int32}[sw]
    a = np.frombuffer(raw, dtype=dtype).astype(np.float32)
    a = (a - 128) / 128 if sw == 1 else a / float(np.iinfo(dtype).max)
    if ch > 1:
        a = a.reshape(-1, ch).mean(axis=1)
    if sr != SR and len(a):
        idx = np.linspace(0, len(a) - 1, int(len(a) * SR / sr))
        a = np.interp(idx, np.arange(len(a)), a).astype(np.float32)
    return a


def write_wav(path: Path, audio: np.ndarray, sr: int = SR) -> None:
    clipped = np.clip(audio, -1.0, 1.0)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((clipped * 32767).astype("<i2").tobytes())


def decode_any(path: Path) -> np.ndarray:
    """Read mp3/m4a/wav/… into float32 mono at SR, via PyAV."""
    if path.suffix.lower() == ".wav":
        return read_wav(path)
    import av
    from av.audio.resampler import AudioResampler
    cont = av.open(str(path))
    rs = AudioResampler(format="s16", layout="mono", rate=SR)
    chunks = []
    for frame in cont.decode(audio=0):
        for out in rs.resample(frame):
            chunks.append(out.to_ndarray().reshape(-1))
    cont.close()
    if not chunks:
        return np.zeros(0, np.float32)
    return np.concatenate(chunks).astype(np.float32) / 32768.0


# ---------------------------------------------------------------- espeak

def espeak(text: str, wpm: int, pitch: int, voice: str, dst: Path,
           gap: int = 1) -> np.ndarray:
    subprocess.run(
        ["espeak-ng", "-v", voice, "-s", str(wpm), "-p", str(pitch),
         "-g", str(gap), "-w", str(dst), text],
        check=True, capture_output=True,
    )
    return read_wav(dst)


# espeak's -s value is not real words-per-minute. Measured on this script with
# -g 1: -s 190 lands at roughly 150 real wpm, the script's intended pace.
BASE_WPM = 190
MAX_WPM = 215      # past this it stops sounding like narration


def synth_cue(text: str, window: float, tmp: Path, voice: str, pitch: int,
              base_wpm: int = BASE_WPM, gap: int = 1) -> np.ndarray:
    """Speak `text` so it fits inside `window` seconds, without sounding rushed."""
    a = espeak(text, base_wpm, pitch, voice, tmp, gap)
    budget = window - 0.28                      # leave a breath before the next cue
    if len(a) / SR > budget > 0.3:
        faster = int(min(MAX_WPM, base_wpm * (len(a) / SR) / budget * 1.02))
        if faster > base_wpm:
            a = espeak(text, faster, pitch, voice, tmp, gap)
    return a


# ---------------------------------------------------------------- music bed

def music_bed(total: float) -> np.ndarray:
    """A very soft, slow synth pad — the storyboard's ambient bed, generated.

    Root movement is a simple i–VI–III–VII loop in A minor at ~8 s per chord,
    sine partials only, long attacks. Royalty-free by construction.
    """
    n = int(total * SR)
    t = np.arange(n) / SR
    out = np.zeros(n, np.float32)
    roots = [220.00, 174.61, 261.63, 196.00]     # A3, F3, C4, G3
    chord_len = 8.0
    for k in range(int(total / chord_len) + 1):
        f0 = roots[k % len(roots)]
        s = int(k * chord_len * SR)
        e = min(n, int((k * chord_len + chord_len + 2.0) * SR))
        if s >= n:
            break
        seg_t = t[s:e] - t[s]
        env = np.minimum(seg_t / 2.5, 1.0) * np.clip((chord_len + 2.0 - seg_t) / 2.5, 0, 1)
        voice = np.zeros_like(seg_t)
        for mult, amp in ((1.0, 0.55), (1.5, 0.22), (2.0, 0.16), (3.0, 0.05)):
            voice += amp * np.sin(2 * np.pi * f0 * mult * seg_t)
        vib = 1 + 0.0015 * np.sin(2 * np.pi * 0.15 * seg_t)
        out[s:e] += (voice * env * vib).astype(np.float32)
    out /= max(1e-6, np.abs(out).max())
    return out * (10 ** (BED_DB / 20))


# ---------------------------------------------------------------- assembly

def build_track(args) -> tuple[np.ndarray, list]:
    cues = load_cues()
    total = max(VIDEO_END, cues[-1].end) + 1.0
    vo = np.zeros(int(total * SR) + SR, np.float32)
    speech_mask = np.zeros_like(vo)

    clips = None
    if args.engine == "files":
        d = Path(args.clips_dir)
        pool = sorted(p for p in d.iterdir()
                      if p.suffix.lower() in {".wav", ".mp3", ".m4a", ".aac", ".flac", ".ogg"})
        if not pool:
            sys.exit(f"no audio files found in {d}")
        clips = pool

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td) / "cue.wav"
        for i, c in enumerate(cues):
            if args.engine == "espeak":
                a = synth_cue(c.text, c.window, tmp, args.voice, args.pitch,
                              args.wpm, args.gap)
            else:
                stamp = f"{int(c.start // 60)}_{int(c.start % 60):02d}"
                match = [p for p in clips if p.stem in (stamp, f"{i:03d}", f"{i + 1:03d}")]
                if not match:
                    print(f"  ! no clip for cue {i} [{stamp}] — silence")
                    continue
                a = decode_any(match[0])
            s = int(c.start * SR)
            e = min(len(vo), s + len(a))
            vo[s:e] += a[: e - s]
            speech_mask[s:e] = 1.0
            over = (len(a) / SR) - c.window
            if over > 0.35:
                print(f"  · cue {i} [{c.start:6.1f}s] runs {over:.1f}s past its window")

    peak = np.abs(vo).max()
    if peak > 0:
        vo *= 0.89 / peak                     # normalise, leave headroom

    mix = vo
    if args.music:
        bed = music_bed(len(vo) / SR)[: len(vo)]
        # duck the bed under speech, with a soft 0.4 s envelope
        k = int(0.4 * SR)
        env = np.convolve(speech_mask, np.ones(k) / k, mode="same")
        duck = 1.0 - (1.0 - 10 ** (DUCK_DB / 20)) * np.clip(env, 0, 1)
        mix = vo + bed * duck
        mix /= max(1.0, np.abs(mix).max() / 0.95)
    return mix, cues


# ---------------------------------------------------------------- mux

def mux(video: Path, wav: Path, dst: Path) -> None:
    """Copy the video stream untouched, add the narration as AAC."""
    import av
    from av.audio.resampler import AudioResampler

    vin, ain = av.open(str(video)), av.open(str(wav))
    out = av.open(str(dst), "w")
    v_in = vin.streams.video[0]
    # stream-copy the video (no re-encode); the helper is named differently
    # across PyAV generations
    if hasattr(out, "add_stream_from_template"):
        v_out = out.add_stream_from_template(v_in)
    else:  # PyAV < 12
        v_out = out.add_stream(template=v_in)
    a_out = out.add_stream("aac", rate=SR)
    a_out.bit_rate = 160_000
    rs = AudioResampler(format="fltp", layout="stereo", rate=SR)

    apkts = []
    for frame in ain.decode(audio=0):
        for f2 in rs.resample(frame):
            apkts.extend(a_out.encode(f2))
    apkts.extend(a_out.encode())

    def tsec(p):
        return float(p.pts * p.time_base) if p.pts is not None else 0.0

    vpkts = (p for p in vin.demux(v_in) if p.dts is not None)
    nv, ai = next(vpkts, None), 0
    while nv is not None or ai < len(apkts):
        take_v = nv is not None and (ai >= len(apkts) or tsec(nv) <= tsec(apkts[ai]))
        if take_v:
            nv.stream = v_out
            out.mux(nv)
            nv = next(vpkts, None)
        else:
            out.mux(apkts[ai])
            ai += 1
    out.close()
    vin.close()
    ain.close()


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--engine", choices=["espeak", "files"], default="espeak")
    ap.add_argument("--clips-dir", default="./vo_takes", help="for --engine files")
    ap.add_argument("--voice", default="en-us+m3", help="espeak-ng voice")
    ap.add_argument("--wpm", type=int, default=BASE_WPM,
                    help="espeak -s value (calibrated: 190 ≈ 150 real wpm)")
    ap.add_argument("--gap", type=int, default=1, help="espeak word gap")
    ap.add_argument("--pitch", type=int, default=42, help="espeak pitch 0-99")
    ap.add_argument("--music", action="store_true", help="add the generated pad bed")
    ap.add_argument("--wav-out", default="narration.wav")
    ap.add_argument("--srt-out", default="narration.srt")
    ap.add_argument("--video", help="video to mux onto (optional)")
    ap.add_argument("--out", help="muxed output path")
    args = ap.parse_args()

    print(f"building narration ({args.engine})…")
    mix, cues = build_track(args)
    write_wav(Path(args.wav_out), mix)
    Path(args.srt_out).write_text(to_srt(cues), encoding="utf-8")
    print(f"  → {args.wav_out}  ({len(mix) / SR:.1f}s)")
    print(f"  → {args.srt_out} ({len(cues)} cues)")

    if args.video:
        dst = args.out or "with_narration.mp4"
        print(f"muxing onto {args.video} …")
        mux(Path(args.video), Path(args.wav_out), Path(dst))
        print(f"  → {dst}")


if __name__ == "__main__":
    main()

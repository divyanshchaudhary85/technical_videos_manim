"""Join the 11 rendered scenes into one continuous cut — without re-encoding.

The scenes are rendered with identical codec settings, so the packets can be
copied straight through and only their timestamps shifted. That means the
assembled film is bit-for-bit the same picture the renderer produced (no
generation loss), and assembly takes seconds rather than an hour.

    python assemble_cut.py                       # 1080p60 → power_journey_full_1080p.mp4
    python assemble_cut.py --quality 480p15 --out preview.mp4

Add narration afterwards with audio/build_narration.py.
"""

from __future__ import annotations

import argparse
from fractions import Fraction
from pathlib import Path

import av

SCENES = [
    ("s01_cold_open", "ColdOpen"),
    ("s02_roadmap", "Roadmap"),
    ("s03_towers", "TowersAndInsulators"),
    ("s04_arrester", "SurgeArrester"),
    ("s05_disconnect", "DisconnectSwitch"),
    ("s06_breaker", "CircuitBreakerScene"),
    ("s07_instrument_transformers", "InstrumentTransformers"),
    ("s08_power_transformer", "PowerTransformerScene"),
    ("s09_feeder_protection", "FeederProtection"),
    ("s10_recap", "AssemblyRecap"),
    ("s11_outro", "Outro"),
]


def clip_paths(root: Path, quality: str) -> list[Path]:
    out = []
    for folder, scene in SCENES:
        p = root / "media" / "videos" / folder / quality / f"{scene}.mp4"
        if not p.exists():
            raise SystemExit(f"missing render: {p}\n  render it first: "
                             f"manim render -qh {folder}.py {scene}")
        out.append(p)
    return out


def concat(clips: list[Path], dst: Path) -> float:
    out = av.open(str(dst), "w")
    ostream = None
    offset = 0            # in output time_base units
    total = 0.0

    for path in clips:
        cont = av.open(str(path))
        vin = cont.streams.video[0]
        if ostream is None:
            if hasattr(out, "add_stream_from_template"):
                ostream = out.add_stream_from_template(vin)
            else:
                ostream = out.add_stream(template=vin)
        tb: Fraction = vin.time_base
        last_end = 0
        for pkt in cont.demux(vin):
            if pkt.dts is None:
                continue
            dur = pkt.duration or 0
            pkt.pts = (pkt.pts or 0) + offset
            pkt.dts = pkt.dts + offset
            pkt.stream = ostream
            out.mux(pkt)
            last_end = max(last_end, pkt.pts + dur)
        offset = last_end
        total = float(offset * tb)
        print(f"  + {path.name:32s} → {total:7.2f}s")
        cont.close()

    out.close()
    return total


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--quality", default="1080p60",
                    help="render folder: 1080p60 | 720p30 | 480p15 | 2160p60")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    root = Path(__file__).resolve().parent
    dst = Path(args.out or f"power_journey_full_{args.quality.split('p')[0]}p.mp4")
    clips = clip_paths(root, args.quality)
    print(f"assembling {len(clips)} scenes ({args.quality}) …")
    total = concat(clips, dst)
    print(f"\n{dst}  —  {int(total // 60)}:{total % 60:04.1f}")


if __name__ == "__main__":
    main()

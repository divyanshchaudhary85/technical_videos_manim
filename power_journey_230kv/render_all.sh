#!/usr/bin/env bash
# Render every scene of "The Journey from 230 kV to Your Street", in order.
#
#   ./render_all.sh          # production: 1080p60 (-qh)
#   ./render_all.sh -ql      # fast preview: 480p15
#   ./render_all.sh -qk      # 4K if you're feeling fancy
#
# Output lands in media/videos/<scene-file>/<quality>/<SceneName>.mp4.
# Concatenate in that order (plus voiceover from NARRATION.md) for the full cut.

set -euo pipefail
cd "$(dirname "$0")"

QUALITY="${1:--qh}"

SCENES=(
  "s01_cold_open.py ColdOpen"
  "s02_roadmap.py Roadmap"
  "s03_towers.py TowersAndInsulators"
  "s04_arrester.py SurgeArrester"
  "s05_disconnect.py DisconnectSwitch"
  "s06_breaker.py CircuitBreakerScene"
  "s07_instrument_transformers.py InstrumentTransformers"
  "s08_power_transformer.py PowerTransformerScene"
  "s09_feeder_protection.py FeederProtection"
  "s10_recap.py AssemblyRecap"
  "s11_outro.py Outro"
)

for entry in "${SCENES[@]}"; do
  # shellcheck disable=SC2086
  manim render "$QUALITY" $entry
done

echo
echo "All ${#SCENES[@]} scenes rendered at quality '$QUALITY'."

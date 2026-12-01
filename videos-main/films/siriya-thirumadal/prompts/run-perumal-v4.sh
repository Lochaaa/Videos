#!/usr/bin/env bash
# Perumal look S v4 (director 2026-12-01: "its stern. not calm and composed and motherly"). Face close-up first.
# Run from videos-main/:  bash films/siriya-thirumadal/prompts/run-perumal-v4.sh
set -uo pipefail
cd "$(dirname "$0")/../../.."
STYLE_REF=films/mudhal-alvars/renders/style-c/style-c-c2-scene-codex.png
[[ -f $STYLE_REF ]] || STYLE_REF=library/characters/adal-ma/sheet/style-c/adal-ma-element-threequarter-c2.png
SHEET=library/characters/perumal/sheet/style-c/perumal-turnaround-c1-codex.png
P=films/siriya-thirumadal/prompts; D=library/characters/perumal/explorations
for n in perumal-S-face-v4 perumal-S-explore-v4; do
  [[ -e $D/$n.png ]] && { echo "skip $n (exists)"; continue; }
  if bash tools/codex-image.sh "$P/$n.md" "$D/$n.png" "$STYLE_REF" "$SHEET"; then echo "done $D/$n.png"; else echo "FAILED $n"; fi &
done
wait

#!/usr/bin/env bash
# Sundara Perumal v1 (director 2026-12-02: a new Perumal for this film). Face close-up + full body. No old Perumal refs.
# Run from videos-main/:  bash films/siriya-thirumadal/prompts/run-sundara-perumal.sh
set -uo pipefail
cd "$(dirname "$0")/../../.."
chmod +x tools/*.sh 2>/dev/null
STYLE_REF=films/mudhal-alvars/renders/style-c/style-c-c2-scene-codex.png
[[ -f $STYLE_REF ]] || STYLE_REF=library/characters/adal-ma/sheet/style-c/adal-ma-element-threequarter-c2.png
P=films/siriya-thirumadal/prompts; D=library/characters/sundara-perumal/explorations
for n in sundara-perumal-face-v1 sundara-perumal-explore-v1; do
  [[ -e $D/$n.png ]] && { echo "skip $n (exists)"; continue; }
  if bash tools/codex-image.sh "$P/$n.md" "$D/$n.png" "$STYLE_REF"; then echo "done $D/$n.png"; else echo "FAILED $n"; fi &
done
wait
echo "finished; refresh the review app (Characters tab)"

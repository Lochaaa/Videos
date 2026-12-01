#!/usr/bin/env bash
# Director notes of 2026-12-01 (review app): six new explorations with Codex (free).
# Perumal: a Siriya-only look S (director 2026-12-01); the locked design is untouched.
# Run from videos-main/:  bash films/siriya-thirumadal/prompts/run-notes-20261201.sh
set -uo pipefail
cd "$(dirname "$0")/../../.."
chmod +x tools/*.sh 2>/dev/null
STYLE_REF=films/mudhal-alvars/renders/style-c/style-c-c2-scene-codex.png
[[ -f $STYLE_REF ]] || STYLE_REF=library/characters/adal-ma/sheet/style-c/adal-ma-element-threequarter-c2.png
command -v codex >/dev/null || { echo "Codex CLI not found: npm i -g @openai/codex, then codex login"; exit 1; }
P=films/siriya-thirumadal/prompts
ALVAR_FACE=library/characters/thirumangai-alvar/sheet/style-c/thirumangai-alvar-B-expressions-c1-codex.png
THOZHI_B=library/characters/nayaki-thozhis/explorations/nayaki-thozhis-b-explore-v2.png
run() { # prompt-name character-id version [extra refs...]
  local name=$1 id=$2 v=$3; shift 3
  local out=library/characters/$id/explorations/$name-explore-$v.png
  [[ -e $out ]] && { echo "skip $out (exists)"; return; }
  if bash tools/codex-image.sh "$P/$name-explore-$v.md" "$out" "$STYLE_REF" "$@"; then echo "done $out"; else echo "FAILED $out"; fi
}
[[ -f $THOZHI_B ]] || { echo "note: $THOZHI_B not found, friend B runs without her v2 image"; THOZHI_B=; }
run parakala-nayaki parakala-nayaki v4 "$ALVAR_FACE" &
run nayaki-mother nayaki-mother v2 "$ALVAR_FACE" &
run yashoda yashoda v2 &
wait
run nayaki-thozhis-b nayaki-thozhis v3 ${THOZHI_B:+"$THOZHI_B"} &
run street-folk-b street-folk v2 &
run street-folk-d street-folk v2 &
wait
SHEET=library/characters/perumal/sheet/style-c/perumal-turnaround-c1-codex.png
run perumal-S perumal v3 "$SHEET" &
if [[ ! -e library/characters/perumal/explorations/perumal-S-face-v3.png ]]; then
  if bash tools/codex-image.sh "$P/perumal-S-face-v3.md" library/characters/perumal/explorations/perumal-S-face-v3.png "$STYLE_REF" "$SHEET"; then echo "done perumal-S-face-v3"; else echo "FAILED perumal-S-face-v3"; fi &
fi
wait
echo "finished; refresh the review app (Characters tab)"

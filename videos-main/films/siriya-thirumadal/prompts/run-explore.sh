#!/usr/bin/env bash
# Generate the 12 Siriya Thirumadal character explorations with Codex (free).
# Latest versions: Nayaki v4, mother v2, yashoda v2, friend B v3, street folk B and D v2 (director notes 2026-12-01); A, C friends v2; rest v1.
# Run from the repository root (videos-main/) on a machine with the Codex CLI logged in
# and the shared media copied in (the Style C anchor image is not in git).
#   bash films/siriya-thirumadal/prompts/run-explore.sh
set -uo pipefail
cd "$(dirname "$0")/../../.."
STYLE_REF=films/mudhal-alvars/renders/style-c/style-c-c2-scene-codex.png
if [[ ! -f $STYLE_REF ]]; then
  # Fresh clone without the shared media: use Adal Ma's approved Style C sheet (in git). It is a horse, so it
  # carries the technique (ink line, washes, paper) without a human face to copy.
  STYLE_REF=library/characters/adal-ma/sheet/style-c/adal-ma-element-threequarter-c2.png
  echo "style anchor not found; using $STYLE_REF"
fi
command -v codex >/dev/null || { echo "Codex CLI not found: npm i -g @openai/codex, then codex login"; exit 1; }
P=films/siriya-thirumadal/prompts
ALVAR_FACE=library/characters/thirumangai-alvar/sheet/style-c/thirumangai-alvar-B-expressions-c1-codex.png
run() { # prompt-name character-id [version] [extra refs...]
  local name=$1 id=$2 v=${3:-v1}; shift 3 2>/dev/null || shift $#
  local out=library/characters/$id/explorations/$name-explore-$v.png
  [[ -e $out ]] && { echo "skip $out (exists)"; return; }
  bash tools/codex-image.sh "$P/$name-explore-$v.md" "$out" "$STYLE_REF" "$@" && echo "done $out"
}
run parakala-nayaki parakala-nayaki v4 "$ALVAR_FACE" &
run nayaki-mother nayaki-mother v2 "$ALVAR_FACE" &
run nayaki-thozhis-a nayaki-thozhis v2 &
run nayaki-thozhis-b nayaki-thozhis v3 &
wait
run nayaki-thozhis-c nayaki-thozhis v2 &
run madal-youth madal-youth &
run street-folk-a street-folk &
run street-folk-b street-folk v2 &
wait
run street-folk-c street-folk &
run street-folk-d street-folk v2 &
run child-krishna child-krishna &
run yashoda yashoda v2 &
wait
echo "all done: library/characters/*/explorations/*-explore-v*.png"

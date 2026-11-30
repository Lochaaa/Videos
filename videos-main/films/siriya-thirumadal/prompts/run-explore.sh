#!/usr/bin/env bash
# Generate the 12 Siriya Thirumadal character explorations with Codex (free).
# Nayaki and the three friends use v2 prompts (director notes 2026-11-30); the rest are v1.
# Run from the repository root (videos-main/) on a machine with the Codex CLI logged in
# and the shared media copied in (the Style C anchor image is not in git).
#   bash films/siriya-thirumadal/prompts/run-explore.sh
set -uo pipefail
cd "$(dirname "$0")/../../.."
STYLE_REF=films/mudhal-alvars/renders/style-c/style-c-c2-scene-codex.png
[[ -f $STYLE_REF ]] || { echo "missing $STYLE_REF (copy the shared media first)"; exit 1; }
P=films/siriya-thirumadal/prompts
ALVAR_FACE=library/characters/thirumangai-alvar/sheet/style-c/thirumangai-alvar-B-expressions-c1-codex.png
run() { # prompt-name character-id [version] [extra refs...]
  local name=$1 id=$2 v=${3:-v1}; shift 3 2>/dev/null || shift $#
  local out=library/characters/$id/explorations/$name-explore-$v.png
  [[ -e $out ]] && { echo "skip $out (exists)"; return; }
  tools/codex-image.sh "$P/$name-explore-$v.md" "$out" "$STYLE_REF" "$@" && echo "done $out"
}
run parakala-nayaki parakala-nayaki v2 "$ALVAR_FACE" &
run nayaki-mother nayaki-mother &
run nayaki-thozhis-a nayaki-thozhis v2 &
run nayaki-thozhis-b nayaki-thozhis v2 &
wait
run nayaki-thozhis-c nayaki-thozhis v2 &
run madal-youth madal-youth &
run street-folk-a street-folk &
run street-folk-b street-folk &
wait
run street-folk-c street-folk &
run street-folk-d street-folk &
run child-krishna child-krishna &
run yashoda yashoda &
wait
echo "all done: library/characters/*/explorations/*-explore-v*.png"

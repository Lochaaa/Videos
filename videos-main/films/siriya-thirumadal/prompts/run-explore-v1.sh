#!/usr/bin/env bash
# Generate the 12 Siriya Thirumadal character explorations (v1) with Codex (free).
# Run from the repository root (videos-main/) on a machine with the Codex CLI logged in
# and the shared media copied in (the Style C anchor image is not in git).
#   bash films/siriya-thirumadal/prompts/run-explore-v1.sh
set -uo pipefail
cd "$(dirname "$0")/../../.."
STYLE_REF=films/mudhal-alvars/renders/style-c/style-c-c2-scene-codex.png
[[ -f $STYLE_REF ]] || { echo "missing $STYLE_REF (copy the shared media first)"; exit 1; }
P=films/siriya-thirumadal/prompts
run() { # prompt-name character-id
  local out=library/characters/$2/explorations/$1-explore-v1.png
  [[ -e $out ]] && { echo "skip $out (exists)"; return; }
  tools/codex-image.sh "$P/$1-explore-v1.md" "$out" "$STYLE_REF" && echo "done $out"
}
run parakala-nayaki parakala-nayaki &
run nayaki-mother nayaki-mother &
run nayaki-thozhis-a nayaki-thozhis &
run nayaki-thozhis-b nayaki-thozhis &
wait
run nayaki-thozhis-c nayaki-thozhis &
run madal-youth madal-youth &
run street-folk-a street-folk &
run street-folk-b street-folk &
wait
run street-folk-c street-folk &
run street-folk-d street-folk &
run child-krishna child-krishna &
run yashoda yashoda &
wait
echo "all done: library/characters/*/explorations/*-explore-v1.png"

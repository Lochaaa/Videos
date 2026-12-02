#!/usr/bin/env bash
# Director 2026-12-02: "remove the blouse ... only chest bands". 8 new explorations with Codex (free).
# Includes Nayaki's plait (v6 = v5 + chest band) and the 2026-12-02 notes for mother, friend C and Yashoda.
# Run from videos-main/:  bash films/siriya-thirumadal/prompts/run-chestband-20261202.sh
set -uo pipefail
cd "$(dirname "$0")/../../.."
chmod +x tools/*.sh 2>/dev/null
STYLE_REF=films/mudhal-alvars/renders/style-c/style-c-c2-scene-codex.png
[[ -f $STYLE_REF ]] || STYLE_REF=library/characters/adal-ma/sheet/style-c/adal-ma-element-threequarter-c2.png
command -v codex >/dev/null || { echo "Codex CLI not found: npm i -g @openai/codex, then codex login"; exit 1; }
P=films/siriya-thirumadal/prompts; C=library/characters
ALVAR_FACE=$C/thirumangai-alvar/sheet/style-c/thirumangai-alvar-B-expressions-c1-codex.png
newest() { local f; f=$(ls -t $1 2>/dev/null | head -1); echo "${f:-$2}"; }
gen() { # prompt-name character-id [refs...]
  local name=$1 id=$2; shift 2
  local out=$C/$id/explorations/$name.png
  [[ -e $out ]] && { echo "skip $out (exists)"; return; }
  if bash tools/codex-image.sh "$P/$name.md" "$out" "$STYLE_REF" "$@"; then echo "done $out"; else echo "FAILED $out"; fi
}
gen parakala-nayaki-explore-v6 parakala-nayaki "$ALVAR_FACE" &
gen yashoda-explore-v4 yashoda &
gen street-folk-b-explore-v3 street-folk &
gen street-folk-d-explore-v3 street-folk &
wait
NAYAKI=$(newest "$C/parakala-nayaki/explorations/parakala-nayaki-explore-v*.png" "$ALVAR_FACE")
gen nayaki-mother-explore-v4 nayaki-mother "$NAYAKI" &
gen nayaki-thozhis-a-explore-v3 nayaki-thozhis &
B2=$C/nayaki-thozhis/explorations/nayaki-thozhis-b-explore-v2.png
C2=$C/nayaki-thozhis/explorations/nayaki-thozhis-c-explore-v2.png
if [[ -f $B2 ]]; then gen nayaki-thozhis-b-explore-v4 nayaki-thozhis "$B2" & else gen nayaki-thozhis-b-explore-v4 nayaki-thozhis & fi
if [[ -f $C2 ]]; then gen nayaki-thozhis-c-explore-v4 nayaki-thozhis "$C2" & else gen nayaki-thozhis-c-explore-v4 nayaki-thozhis & fi
wait
echo "finished; refresh the review app (Characters tab)"

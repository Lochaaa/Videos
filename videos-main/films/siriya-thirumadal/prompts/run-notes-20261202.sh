#!/usr/bin/env bash
# Director notes of 2026-12-02 (review app): 8 new explorations with Codex (free).
# Run from videos-main/:  bash films/siriya-thirumadal/prompts/run-notes-20261202.sh
set -uo pipefail
cd "$(dirname "$0")/../../.."
chmod +x tools/*.sh 2>/dev/null
STYLE_REF=films/mudhal-alvars/renders/style-c/style-c-c2-scene-codex.png
[[ -f $STYLE_REF ]] || STYLE_REF=library/characters/adal-ma/sheet/style-c/adal-ma-element-threequarter-c2.png
command -v codex >/dev/null || { echo "Codex CLI not found: npm i -g @openai/codex, then codex login"; exit 1; }
P=films/siriya-thirumadal/prompts; C=library/characters
ALVAR_FACE=$C/thirumangai-alvar/sheet/style-c/thirumangai-alvar-B-expressions-c1-codex.png
PERUMAL=$C/perumal/sheet/style-c/perumal-turnaround-c1-codex.png
# newest existing image of a pattern, or a fallback
newest() { local f; f=$(ls -t $1 2>/dev/null | head -1); echo "${f:-$2}"; }
NAYAKI=$(newest "$C/parakala-nayaki/explorations/parakala-nayaki-explore-v*.png" "$ALVAR_FACE")
THOZHI_C=$(newest "$C/nayaki-thozhis/explorations/nayaki-thozhis-c-explore-v2.png" "")
gen() { # prompt-file-name character-id [refs...]
  local name=$1 id=$2; shift 2
  local out=$C/$id/explorations/$name.png
  [[ -e $out ]] && { echo "skip $out (exists)"; return; }
  if bash tools/codex-image.sh "$P/$name.md" "$out" "$STYLE_REF" "$@"; then echo "done $out"; else echo "FAILED $out"; fi
}
echo "mother likeness ref: $NAYAKI"
gen parakala-nayaki-explore-v5 parakala-nayaki "$ALVAR_FACE" &
gen nayaki-mother-explore-v3 nayaki-mother "$NAYAKI" &
gen perumal-S-face-v5 perumal "$PERUMAL" &
gen perumal-S-explore-v5 perumal "$PERUMAL" &
wait
if [[ -n $THOZHI_C ]]; then gen nayaki-thozhis-c-explore-v3 nayaki-thozhis "$THOZHI_C" &
else echo "note: friend C v2 image not found, running without it"; gen nayaki-thozhis-c-explore-v3 nayaki-thozhis & fi
gen yashoda-explore-v3 yashoda &
gen child-krishna-explore-v2 child-krishna &
gen madal-youth-explore-v2 madal-youth &
wait
echo "finished; refresh the review app (Characters tab)"

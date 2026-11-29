#!/usr/bin/env bash
# Generate one image with Codex's built-in image_gen tool.
#
# Usage: tools/codex-image.sh <prompt-file> <output.png> [ref-image ...]
#
# The prompt file holds the full image prompt, including a line that labels
# each attached reference image by position (e.g. "Image 1: style reference").
# Writes <output.png>, plus <output>.log (Codex transcript) and keeps the prompt
# next to the image as <output>.prompt.md for reproducibility.
set -euo pipefail

if [[ $# -lt 2 ]]; then
  echo "usage: $0 <prompt-file> <output.png> [ref-image ...]" >&2
  exit 2
fi

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PROMPT_FILE="$1"; shift
OUT="$1"; shift

mkdir -p "$(dirname "$OUT")"
OUT_ABS="$(cd "$(dirname "$OUT")" && pwd)/$(basename "$OUT")"
BASE="${OUT_ABS%.*}"

if [[ -e "$OUT_ABS" ]]; then
  echo "refusing to overwrite existing $OUT_ABS (use a new version name)" >&2
  exit 3
fi

IMG_ARGS=()
for ref in "$@"; do
  IMG_ARGS+=(-i "$ref")
done

cp "$PROMPT_FILE" "$BASE.prompt.md"

INSTRUCTION="Use the imagegen skill in built-in image_gen tool mode (not the CLI fallback).
Generate exactly ONE image from the prompt below. Use it verbatim as the image prompt; do not add characters, objects or text it does not ask for.
Attached images are references only; their roles are stated in the prompt.
After generating, copy the generated file from \$CODEX_HOME/generated_images/... to exactly:
$OUT_ABS
Do not create or modify any other file. Reply with only the final saved path.

--- IMAGE PROMPT ---
$(cat "$PROMPT_FILE")"

codex exec \
  -s workspace-write \
  -C "$ROOT" \
  ${IMG_ARGS[@]+"${IMG_ARGS[@]}"} \
  -o "$BASE.last.txt" \
  "$INSTRUCTION" </dev/null >"$BASE.log" 2>&1 || {
    echo "codex exec failed; see $BASE.log" >&2
    exit 1
  }

if [[ ! -s "$OUT_ABS" ]]; then
  echo "codex finished but $OUT_ABS is missing; see $BASE.log" >&2
  exit 1
fi
echo "$OUT_ABS"

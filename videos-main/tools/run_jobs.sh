#!/usr/bin/env bash
# Run Codex image jobs in parallel.
# Usage: tools/run_jobs.sh <jobs.txt> [concurrency=4]
# Each line of jobs.txt: <prompt.md> <out.png> [ref ...]  (no spaces in paths)
# Skips jobs whose output already exists. Prints one OK/FAIL/LIMIT line per job and a summary.
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
JOBS="$1"; N="${2:-4}"
LIMIT_FLAG="$(mktemp -u)"

run_one() {
  local prompt="$1" out="$2"; shift 2
  if [[ -s "$out" ]]; then echo "SKIP  $out"; return 0; fi
  if "$ROOT/tools/codex-image.sh" "$prompt" "$out" "$@" >/dev/null 2>&1 || [[ -s "$out" ]]; then
    echo "OK    $out"
  elif sleep 1; grep -qiE "usage limit|usage_limit" "${out%.*}.log" 2>/dev/null; then
    echo "LIMIT $out"
    : > "$LIMIT_FLAG"
  else
    echo "FAIL  $out"
  fi
}

total=0
while read -r -a job; do
  [[ ${#job[@]} -lt 2 ]] && continue
  total=$((total + 1))
  while [[ $(jobs -rp | wc -l) -ge $N ]]; do sleep 2; done
  if [[ -e "$LIMIT_FLAG" ]]; then echo "STOP  usage limit hit; not starting: ${job[1]}"; continue; fi
  run_one "${job[@]}" < /dev/null &
done < "$JOBS"
wait
rm -f "$LIMIT_FLAG"
echo "done: $total jobs"

#!/usr/bin/env bash
# Keep the director's computer and the studio in sync, automatically (director 2026-11-29).
#
# Usage (from anywhere; leave it running in its own terminal window):
#   tools/studio_sync.sh <film> [minutes=5]        loop forever: notes pushed within ~10 s; pull + Codex jobs every <minutes>
#   tools/studio_sync.sh <film> --once             one round of everything, then exit
#
# Each round:
#   1. git pull (fast-forward, keeps local work) to get Claude's newest prompts and job lists.
#   2. Runs the film's ACTIVE Codex job list films/<film>/dailies/codex-queue.txt with tools/run_jobs.sh
#      (free; skips images that already exist; never overwrites). Claude edits only this one list.
#   3. Puts every new image from that list into the review app's "To review" tab
#      (tools/review_inbox.py ask), once per image.
#   4. Commits and pushes the director's record: dailies/inbox.jsonl, inbox-status.json, review-queue.json,
#      and new cast line-up images (the only images git keeps; see .gitignore). Exploration images stay local.
#
# Ownership (to avoid merge conflicts): the director's computer owns dailies/inbox.jsonl, inbox-status.json and
# review-queue.json; Claude reads them and answers in chat, and only edits prompts, gitas and codex-queue.txt.
# Paid generation (Higgsfield) is never run here.
set -uo pipefail

FILM="${1:?usage: tools/studio_sync.sh <film> [minutes|--once]}"
ARG="${2:-5}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
GITROOT="$(git -C "$ROOT" rev-parse --show-toplevel)"
FD="$ROOT/films/$FILM"
QUEUE="$FD/dailies/codex-queue.txt"
[[ -d "$FD" ]] || { echo "no film $FILM"; exit 2; }
[[ -f "$HOME/.venvs/video-ai/bin/activate" ]] && source "$HOME/.venvs/video-ai/bin/activate"
cd "$ROOT"

log() { echo "[$(date +%H:%M:%S)] $*"; }

asked() {   # is this media path already a review item?
  python3 - "$FD/dailies/review-queue.json" "$1" <<'EOF'
import json, sys
from pathlib import Path
p = Path(sys.argv[1])
q = json.loads(p.read_text()) if p.exists() else {"items": []}
sys.exit(0 if any(sys.argv[2] in (i.get("media") or []) for i in q["items"]) else 1)
EOF
}

LOCK="$GITROOT/.git/studio_sync.lock"
lock()   { for _ in $(seq 120); do mkdir "$LOCK" 2>/dev/null && return 0; sleep 0.5; done; rm -rf "$LOCK"; mkdir "$LOCK"; }
unlock() { rmdir "$LOCK" 2>/dev/null || true; }

pull_() {
  lock
  if ! git -C "$GITROOT" pull --rebase --autostash --quiet 2>/tmp/studio_sync_pull.err; then
    log "git pull failed:"; cat /tmp/studio_sync_pull.err; git -C "$GITROOT" rebase --abort 2>/dev/null
  fi
  unlock
}

jobs_() {
  # run the active Codex list (free; skips existing images), then put each new image into "To review"
  [[ -s "$QUEUE" ]] || return 0
  log "running $(grep -c . "$QUEUE") job(s) from dailies/codex-queue.txt (existing images are skipped)"
  tools/run_jobs.sh "$QUEUE" 2 | grep -v '^SKIP' || true
  while read -r -a job; do
    [[ ${#job[@]} -ge 2 ]] || continue
    out="${job[1]}"; [[ -s "$out" ]] || continue
    case "$out" in
      library/characters/*/explorations/*)
        cid="$(echo "$out" | cut -d/ -f3)"; media="characters/$cid/explorations/$(basename "$out")"; target="character:$cid" ;;
      films/"$FILM"/*)
        media="${out#films/$FILM/}"; target="general" ;;
      *) continue ;;
    esac
    asked "$media" && continue
    python3 tools/review_inbox.py ask "$FILM" --kind look --title "New design: $(basename "$out" .png)" \
      --target "$target" --media "$media" --look "Approve, or leave a note on what to change." >/dev/null \
      && log "to review: $media"
  done < "$QUEUE"
}

push_() {
  # the director's record: notes, approvals, review items and new line-ups; pushed as soon as they change
  lock
  for f in "$FD/dailies/inbox.jsonl" "$FD/dailies/inbox-status.json" "$FD/dailies/review-queue.json" "$FD/characters/_lineups"; do
    [[ -e "$f" ]] && git -C "$GITROOT" add "$f"
  done
  if ! git -C "$GITROOT" diff --cached --quiet; then
    git -C "$GITROOT" commit --quiet -m "$FILM: director's review notes and new line-ups (studio_sync)"
    git -C "$GITROOT" pull --rebase --autostash --quiet 2>/dev/null || git -C "$GITROOT" rebase --abort 2>/dev/null
    git -C "$GITROOT" push --quiet && log "pushed notes to GitHub" || log "git push failed (check your GitHub login)"
  fi
  unlock
}

if [[ "$ARG" == "--once" ]]; then pull_; jobs_; push_; exit 0; fi
log "studio_sync for $FILM: notes pushed within ~10 s; pull + Codex jobs every $ARG min. Leave running; Ctrl-C to stop."
( while true; do pull_; jobs_; sleep $((ARG * 60)); done ) &
SLOW=$!
trap 'kill $SLOW 2>/dev/null; unlock; exit 0' INT TERM
while true; do push_; sleep 10; done

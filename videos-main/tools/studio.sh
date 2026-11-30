#!/usr/bin/env bash
# One command to run the Studio Review app on the director's computer (WSL or Mac/Linux).
#
#   tools/studio.sh            start the review app (if not running) + studio_sync for the film, open the browser
#   tools/studio.sh status     is the app / sync running?
#   tools/studio.sh stop       stop both
#
# Both run in the background (logs: ~/.studio/review.log, ~/.studio/sync.log). On Mac/Linux closing the terminal is fine.
# Windows/WSL: WSL stops background programs when its last window closes, so use tools/Studio-Review.bat: it keeps
# one small window open (minimise it; closing it stops the app).
set -uo pipefail
FILM="${FILM:-yaksha-prashna}"
PORT="${PORT:-8765}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
LOGS="$HOME/.studio"; mkdir -p "$LOGS"
[[ -f "$HOME/.venvs/video-ai/bin/activate" ]] && source "$HOME/.venvs/video-ai/bin/activate"
cd "$ROOT"

up()      { (echo > "/dev/tcp/127.0.0.1/$PORT") 2>/dev/null; }
syncing() { pgrep -f "studio_sync.sh $FILM" >/dev/null; }

case "${1:-start}" in
  stop)
    pkill -f "review_app/server.py" && echo "review app stopped" || echo "review app was not running"
    pkill -f "studio_sync.sh" && echo "sync stopped" || echo "sync was not running"
    exit 0 ;;
  status)
    up && echo "review app: running on http://localhost:$PORT" || echo "review app: not running"
    syncing && echo "sync: running ($FILM)" || echo "sync: not running"
    exit 0 ;;
esac

python3 -c "import yaml" 2>/dev/null || { echo "Python packages missing. Run once:"; echo "  python3 -m venv ~/.venvs/video-ai && ~/.venvs/video-ai/bin/pip install -r $ROOT/requirements.txt"; exit 1; }

if up; then
  echo "review app: already running"
else
  pkill -CONT -f "review_app/server.py" 2>/dev/null; pkill -f "review_app/server.py" 2>/dev/null; sleep 1   # a copy paused with Ctrl-Z holds the port
  nohup python3 tools/review_app/server.py --port "$PORT" > "$LOGS/review.log" 2>&1 &
  for _ in $(seq 20); do up && break; sleep 0.5; done
  if up; then echo "review app: started"; else echo "review app did not start. Last lines of $LOGS/review.log:"; tail -n 20 "$LOGS/review.log"; exit 1; fi
fi

if [[ -x tools/studio_sync.sh ]] && ! syncing; then
  nohup tools/studio_sync.sh "$FILM" > "$LOGS/sync.log" 2>&1 &
  echo "sync: started for $FILM (log: $LOGS/sync.log)"
fi

URL="http://localhost:$PORT"
echo "open: $URL"
if command -v explorer.exe >/dev/null; then explorer.exe "$URL" >/dev/null 2>&1 || true
elif command -v open >/dev/null; then open "$URL"
elif command -v xdg-open >/dev/null; then xdg-open "$URL" >/dev/null 2>&1 || true; fi

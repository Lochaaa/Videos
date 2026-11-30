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

# The tools need Python 3.11+ (macOS ships 3.9). Point at a new enough interpreter when the venv is missing or old.
if ! python3 -c 'import sys, yaml; sys.exit(sys.version_info < (3, 11))' 2>/dev/null; then
  NEWPY=""
  for c in python3.13 python3.12 python3.11 /opt/homebrew/bin/python3.1[1-3] /usr/local/bin/python3.1[1-3]; do
    command -v "$c" >/dev/null 2>&1 && "$c" -c 'import sys; sys.exit(sys.version_info < (3, 11))' 2>/dev/null && { NEWPY="$(command -v "$c")"; break; }
  done
  echo "The studio tools need Python 3.11 or newer with the packages in requirements.txt (found: $(python3 --version 2>&1))."
  if [[ -n "$NEWPY" ]]; then
    echo "Run once:"
    echo "  rm -rf ~/.venvs/video-ai && $NEWPY -m venv ~/.venvs/video-ai && ~/.venvs/video-ai/bin/pip install -r $ROOT/requirements.txt"
  else
    echo "Install Python 3.12 first (Mac: brew install python@3.12, or the installer from python.org; Ubuntu: sudo apt install python3-full), then run tools/studio.sh again."
  fi
  exit 1
fi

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

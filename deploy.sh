#!/usr/bin/env bash
# Replaces the running API with this version, then checks that it responds.
set -euo pipefail

DEPLOY_DIR="${DEPLOY_DIR:-$HOME/social-coding-live}"
HOST="${HOST:-127.0.0.1}"
PORT="${PORT:-5000}"
PID_FILE="$DEPLOY_DIR/app.pid"

running() { [ -r "/proc/$1/cmdline" ] && tr '\0' ' ' < "/proc/$1/cmdline" | grep -q "flask --app app"; }

mkdir -p "$DEPLOY_DIR"
[ -d "$DEPLOY_DIR/venv" ] || python3 -m venv "$DEPLOY_DIR/venv"
"$DEPLOY_DIR/venv/bin/pip" install -q -r requirements.txt

if [ -f "$PID_FILE" ]; then
  old="$(cat "$PID_FILE")"
  if running "$old"; then
    kill "$old"
    for _ in $(seq 10); do running "$old" || break; sleep 1; done
  fi
fi

# Every deployment gets its own folder with all committed files.
release="$(mktemp -d "$DEPLOY_DIR/release-XXXXXX")"
git archive HEAD | tar -x -C "$release"
cd "$release"
# Jenkins stops every process a build starts unless this cookie is changed.
JENKINS_NODE_COOKIE=dontKillMe nohup "$DEPLOY_DIR/venv/bin/python" -m flask --app app run \
  --host "$HOST" --port "$PORT" > app.log 2>&1 < /dev/null &
new=$!
echo "$new" > "$PID_FILE"

for _ in $(seq 10); do
  sleep 1
  kill -0 "$new" 2>/dev/null || break
  if "$DEPLOY_DIR/venv/bin/python" -c "import requests; requests.get('http://127.0.0.1:$PORT/api/status', timeout=2).raise_for_status()" 2>/dev/null; then
    echo "Deployed on port $PORT."
    exit 0
  fi
done

echo "Deployment failed. Last log lines:" >&2
tail -n 20 app.log >&2
exit 1

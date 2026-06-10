#!/usr/bin/env bash
# Start backend + frontend dev servers together.
# Ctrl+C kills both. Logs written to logs/backend.log and logs/frontend.log.

# ── conda (miniforge) ─────────────────────────────────────────
export PATH="/home/shashank/miniforge3/bin:$PATH"

# ── fnm (node/npm) ────────────────────────────────────────────
export PATH="/home/shashank/.local/share/fnm:$PATH"
eval "$(/home/shashank/.local/share/fnm/fnm env)"

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LOGS="$ROOT/logs"
mkdir -p "$LOGS"

BACKEND_PID=""
FRONTEND_PID=""

cleanup() {
  echo ""
  echo "Shutting down..."
  [[ -n "$BACKEND_PID" ]]  && kill "$BACKEND_PID"  2>/dev/null
  [[ -n "$FRONTEND_PID" ]] && kill "$FRONTEND_PID" 2>/dev/null
  wait "$BACKEND_PID"  2>/dev/null
  wait "$FRONTEND_PID" 2>/dev/null
  echo "Done. Logs saved to logs/backend.log and logs/frontend.log"
}

trap cleanup SIGINT SIGTERM

# Clear logs for this session
: > "$LOGS/backend.log"
: > "$LOGS/frontend.log"

echo "================================================"
echo "  Starting dev servers"
echo "  Backend:  http://localhost:8000"
echo "  API docs: http://localhost:8000/docs"
echo "  Frontend: http://localhost:3000"
echo "  Ctrl+C to stop both"
echo ""
echo "  Logs: logs/backend.log"
echo "        logs/frontend.log"
echo "================================================"
echo ""

# ── Backend ───────────────────────────────────────────────────
echo "[backend] Starting... (tailing logs/backend.log)"
cd "$ROOT/backend"
conda run --no-capture-output -n master-resume uvicorn app.main:app --reload --port 8000 \
  2>&1 | tee "$LOGS/backend.log" | sed 's/^/[backend] /' &
BACKEND_PID=$!

# ── Frontend ──────────────────────────────────────────────────
echo "[frontend] Starting... (tailing logs/frontend.log)"
cd "$ROOT/frontend"
npm run dev 2>&1 | tee "$LOGS/frontend.log" | sed 's/^/[frontend] /' &
FRONTEND_PID=$!

# Wait — report crashes
wait "$BACKEND_PID"
BACKEND_EXIT=$?
if [[ $BACKEND_EXIT -ne 0 && $BACKEND_EXIT -ne 130 ]]; then
  echo ""
  echo "================================================"
  echo "  [backend] CRASHED (exit code $BACKEND_EXIT)"
  echo "  Check logs/backend.log for details."
  echo "================================================"
  tail -30 "$LOGS/backend.log"
fi

wait "$FRONTEND_PID"
FRONTEND_EXIT=$?
if [[ $FRONTEND_EXIT -ne 0 && $FRONTEND_EXIT -ne 130 ]]; then
  echo ""
  echo "================================================"
  echo "  [frontend] CRASHED (exit code $FRONTEND_EXIT)"
  echo "  Check logs/frontend.log for details."
  echo "================================================"
  tail -30 "$LOGS/frontend.log"
fi

echo ""
echo "Both servers stopped. Press Enter to close."
read -r

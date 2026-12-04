#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PID_DIR="$ROOT_DIR/.pids"
LOG_DIR="$ROOT_DIR/.logs"
mkdir -p "$PID_DIR" "$LOG_DIR"

echo "=== APPZEON Platform Startup ==="

if [ ! -f "$ROOT_DIR/.env" ]; then
  if [ -f "$ROOT_DIR/.env.example" ]; then
    cp "$ROOT_DIR/.env.example" "$ROOT_DIR/.env"
    echo "[INFO] Created .env from .env.example"
  else
    echo "[ERROR] Missing .env and .env.example"
    exit 1
  fi
fi

set -a
source "$ROOT_DIR/.env"
set +a

command -v python >/dev/null 2>&1 || { echo "[ERROR] python is required"; exit 1; }
command -v npm >/dev/null 2>&1 || { echo "[ERROR] npm is required"; exit 1; }

# 1. Setup & Start FastAPI Backend
cd "$ROOT_DIR/backend"
if [ ! -d "venv" ]; then
  echo "[INFO] Creating Python virtual environment..."
  python -m venv venv
fi
source venv/Scripts/activate
pip install -q -r requirements.txt

BACKEND_PORT="${BACKEND_PORT:-8000}"
nohup uvicorn app.main:app --host 0.0.0.0 --port "$BACKEND_PORT" > "$LOG_DIR/backend.log" 2>&1 &
echo $! > "$PID_DIR/backend.pid"
echo "[OK] Backend started on http://localhost:$BACKEND_PORT (PID $(cat "$PID_DIR/backend.pid"))"

# 2. Setup & Start Next.js Frontend
cd "$ROOT_DIR/frontend"
if [ ! -d "node_modules" ]; then
  echo "[INFO] Installing frontend dependencies..."
  npm install --silent
fi

FRONTEND_PORT="${FRONTEND_PORT:-3000}"
nohup npm run dev -- -p "$FRONTEND_PORT" > "$LOG_DIR/frontend.log" 2>&1 &
echo $! > "$PID_DIR/frontend.pid"
echo "[OK] Frontend started on http://localhost:$FRONTEND_PORT (PID $(cat "$PID_DIR/frontend.pid"))"

echo "=== All services running. Swagger UI: http://localhost:$BACKEND_PORT/docs ==="

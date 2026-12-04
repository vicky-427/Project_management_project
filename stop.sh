#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PID_DIR="$ROOT_DIR/.pids"

stop_service() {
  local name="$1"
  local pid_file="$PID_DIR/${name}.pid"

  if [ -f "$pid_file" ]; then
    local pid
    pid=$(cat "$pid_file")
    if kill -0 "$pid" 2>/dev/null; then
      echo "[INFO] Stopping $name (PID $pid) and child processes..."
      pkill -TERM -P "$pid" 2>/dev/null || true
      kill -TERM "$pid" 2>/dev/null || true
      sleep 1
      if kill -0 "$pid" 2>/dev/null; then
        pkill -KILL -P "$pid" 2>/dev/null || true
        kill -KILL "$pid" 2>/dev/null || true
      fi
      echo "[OK] $name stopped."
    else
      echo "[WARN] $name PID $pid not running."
    fi
    rm -f "$pid_file"
  else
    echo "[INFO] No PID file found for $name."
  fi
}

stop_service "backend"
stop_service "frontend"
echo "=== APPZEON services stopped cleanly ==="

#!/usr/bin/env bash
set -u

BASE_DIR="${PREFIX:-/data/data/com.termux/files/usr}/opt/sistema_comercial"
CORRELATOR="$BASE_DIR/vortex_realtime_correlator.py"
STATUS_SCRIPT="$BASE_DIR/vortex_status.py"
OUT_LOG="$BASE_DIR/correlator.out"

start_daemon() {
  mkdir -p "$BASE_DIR"
  if pgrep -f "[v]ortex_realtime_correlator.py" >/dev/null 2>&1; then
    echo "[VORTEX-CTL] DAEMON JA ATIVO."
  else
    nohup python3 "$CORRELATOR" > "$OUT_LOG" 2>&1 &
    sleep 1
    echo "[VORTEX-CTL] DAEMON INICIADO."
  fi
  show_status
}

stop_daemon() {
  if pgrep -f "[v]ortex_realtime_correlator.py" >/dev/null 2>&1; then
    pkill -f "[v]ortex_realtime_correlator.py"
    sleep 0.5
    echo "[VORTEX-CTL] DAEMON PARADO."
  else
    echo "[VORTEX-CTL] NENHUM DAEMON ATIVO."
  fi
  show_status
}

show_status() {
  if [ -f "$STATUS_SCRIPT" ]; then
    python3 "$STATUS_SCRIPT"
  else
    echo "[VORTEX-CTL] vortex_status.py nao encontrado em $BASE_DIR"
  fi
}

cmd="${1:-status}"
case "$cmd" in
  start)
    start_daemon
    ;;
  stop)
    stop_daemon
    ;;
  restart)
    stop_daemon
    start_daemon
    ;;
  status|*)
    show_status
    ;;
esac

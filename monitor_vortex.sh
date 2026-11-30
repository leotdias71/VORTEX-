#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail

BASE_DIR="$PREFIX/opt/sistema_comercial"
DB_FILE="$BASE_DIR/vortex_db.json"
LOG_FILE="$BASE_DIR/monitor_continuo.log"
CICLOS="${1:-3}"
INTERVALO="${2:-5}"

echo "=== [VORTEX_MONITOR_CONTINUO_TERMUX] | Ciclos: $CICLOS | Intervalo: ${INTERVALO}s ===" | tee "$LOG_FILE"

for ((i=1; i<=CICLOS; i++)); do
  TS=$(date -Iseconds)
  LOAD=$(awk '{print $1 " " $2 " " $3}' /proc/loadavg 2>/dev/null || echo "0.00 0.00 0.00")
  MEM_AVAIL=$(awk '/MemAvailable/ {print $2 " kB"}' /proc/meminfo 2>/dev/null || echo "0 kB")
  TCP_COUNT=$(awk 'NR>1 {c++} END {print c+0}' /proc/net/tcp /proc/net/tcp6 2>/dev/null)
  UDP_COUNT=$(awk 'NR>1 {c++} END {print c+0}' /proc/net/udp /proc/net/udp6 2>/dev/null)
  TOP_PROC=$(ps -eo pid,pcpu,comm --sort=-pcpu 2>/dev/null | awk 'NR==2 {print $1 ":" $2 "%:" $3}' || echo "indisponivel")

  echo "[$i/$CICLOS] $TS | Load: $LOAD | RAM Livre: $MEM_AVAIL | TCP: $TCP_COUNT | UDP: $UDP_COUNT | TopCPU: $TOP_PROC" | tee -a "$LOG_FILE"

  cat << JSON > "$DB_FILE"
{
  "sistema": "Vortex",
  "versao": "4.1",
  "ambiente": "TERMUX",
  "modulo": "monitor_vortex",
  "ciclo_atual": $i,
  "ciclos_totais": $CICLOS,
  "timestamp": "$TS",
  "telemetria": {
    "load_avg": "$LOAD",
    "ram_disponivel": "$MEM_AVAIL",
    "sockets_tcp": $TCP_COUNT,
    "sockets_udp": $UDP_COUNT,
    "top_processo_cpu": "$TOP_PROC"
  },
  "log_referencia": "$LOG_FILE"
}
JSON

  [ "$i" -lt "$CICLOS" ] && sleep "$INTERVALO"
done

echo "[CONCLUIDO] Monitoramento finalizado. JSON sincronizado em $DB_FILE" | tee -a "$LOG_FILE"

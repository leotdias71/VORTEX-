#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail

BASE_DIR="$PREFIX/opt/sistema_comercial"
DB_FILE="$BASE_DIR/vortex_db.json"
LOG_FILE="$BASE_DIR/detalhe_processos.log"
TIMESTAMP=$(date -Iseconds)

echo "=== [VORTEX_DETALHA_PROCESSOS_TERMUX] | $TIMESTAMP ===" | tee "$LOG_FILE"
echo "Explicacao das colunas: PID=ID do processo | PPID=ID do processo pai | STAT=Estado (R=Rodando, S=Suspenso/Aguardando, D=E/S disco, Z=Zumbi) | %CPU=Uso de CPU | %MEM=Uso de RAM | CMD=Comando" | tee -a "$LOG_FILE"
echo ""

ps -eo pid,ppid,stat,pcpu,pmem,comm --sort=-pcpu 2>/dev/null | head -n 20 | tee -a "$LOG_FILE" || ps aux | head -n 20 | tee -a "$LOG_FILE"

PROC_TOTAL=$(ps -e 2>/dev/null | awk 'NR>1 {c++} END {print c+0}')

cat << JSON > "$DB_FILE"
{
  "sistema": "Vortex",
  "versao": "4.1",
  "ambiente": "TERMUX",
  "modulo": "detalha_processos_vortex",
  "timestamp": "$TIMESTAMP",
  "processos_visiveis_userspace": $PROC_TOTAL,
  "log_referencia": "$LOG_FILE"
}
JSON

echo ""
echo "Total de processos listados no userspace do Termux: $PROC_TOTAL | Log salvo em: $LOG_FILE" | tee -a "$LOG_FILE"

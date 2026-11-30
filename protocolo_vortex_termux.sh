#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail

BASE_DIR="$PREFIX/opt/sistema_comercial"
DB_FILE="$BASE_DIR/vortex_db.json"
LOG_FILE="$BASE_DIR/auditoria_rede_cpu.log"
TIMESTAMP=$(date -Iseconds)

echo "=== [VORTEX_PROTOCOLO_DEFENSIVO_TERMUX] | $TIMESTAMP ===" | tee "$LOG_FILE"

# 1. AUDITORIA DE CONEXOES ATIVAS (TCP/UDP) SEM ROOT
echo "[1/4] Varredura de sockets TCP/UDP ativos (/proc/net):" | tee -a "$LOG_FILE"
CONEXOES_TCP=$(awk 'NR>1 {print $2 " -> " $3 " [STATE:" $4 "]"}' /proc/net/tcp /proc/net/tcp6 2>/dev/null | head -n 25 || true)
echo "${CONEXOES_TCP:-Nenhuma conexao TCP exposta via procfs}" | tee -a "$LOG_FILE"

# 2. TRIAGEM DE PROCESSOS E CARGA DE CPU/MEMORIA
echo "[2/4] Carga de CPU e processos ativos no userspace:" | tee -a "$LOG_FILE"
UPTIME_INFO=$(uptime)
MEM_DISPONIVEL=$(awk '/MemAvailable/ {print $2 " kB"}' /proc/meminfo)
ps -eo pid,pcpu,pmem,comm --sort=-pcpu | head -n 15 | tee -a "$LOG_FILE"

# 3. LIMPEZA DE CACHE DO AMBIENTE TERMUX E TEMPORARIOS INTERNOS
echo "[3/4] Limpando cache APT/pip/TMPDIR no armazenamento interno:" | tee -a "$LOG_FILE"
apt-get clean 2>/dev/null || true
rm -rf "$PREFIX/tmp/"* "$HOME/.cache/"* 2>/dev/null || true
ESPACO_LIVRE=$(df -h "$PREFIX" | awk 'NR==2 {print $4}')

# 4. SINCRONIZACAO DO ESTADO JSON (VORTEX v4.1)
cat << JSON > "$DB_FILE"
{
  "sistema": "Vortex",
  "versao": "4.1",
  "ambiente": "TERMUX",
  "timestamp": "$TIMESTAMP",
  "telemetria": {
    "uptime": "$UPTIME_INFO",
    "ram_disponivel": "$MEM_DISPONIVEL",
    "armazenamento_livre": "$ESPACO_LIVRE"
  },
  "status_auditoria": "CONCLUIDA_SEM_ROOT",
  "log_referencia": "$LOG_FILE"
}
JSON

echo "[4/4] Telemetria sincronizada em: $DB_FILE | Espaco livre: $ESPACO_LIVRE" | tee -a "$LOG_FILE"

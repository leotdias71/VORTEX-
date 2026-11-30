#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail

BASE_DIR="$PREFIX/opt/sistema_comercial"
DB_FILE="$BASE_DIR/vortex_db.json"
LOG_FILE="$BASE_DIR/auditoria_nativa.log"
TIMESTAMP=$(date -Iseconds)

echo "=== [VORTEX_AUDITORIA_NATIVA_TERMUX] | $TIMESTAMP ===" | tee "$LOG_FILE"

# 1. CARGA DE CPU, LOAD AVERAGE E PROCESSOS DO USUARIO
echo "[1/4] Load average e processos visiveis no userspace:" | tee -a "$LOG_FILE"
LOAD_AVG=$(cat /proc/loadavg 2>/dev/null || echo "indisponivel")
echo "LoadAvg: $LOAD_AVG" | tee -a "$LOG_FILE"
ps -eo pid,ppid,pcpu,pmem,comm --sort=-pcpu 2>/dev/null | head -n 15 | tee -a "$LOG_FILE" || ps aux | head -n 15 | tee -a "$LOG_FILE"

# 2. AUDITORIA DE SOCKETS DE REDE LOCAIS (/proc/net)
echo "[2/4] Sockets TCP/UDP registrados em /proc/net:" | tee -a "$LOG_FILE"
for proto in tcp tcp6 udp udp6; do
  if [ -r "/proc/net/$proto" ]; then
    COUNT=$(awk 'NR>1 {c++} END {print c+0}' "/proc/net/$proto")
    echo "  - $proto: $COUNT entradas" | tee -a "$LOG_FILE"
    awk 'NR>1 {print "    " $2 " -> " $3 " [ST:" $4 "]"}' "/proc/net/$proto" | head -n 8 | tee -a "$LOG_FILE"
  fi
done

# 3. LIMPEZA DE CACHE DO TERMUX E ARQUIVOS TEMPORARIOS INTERNOS
echo "[3/4] Limpando cache APT/TMPDIR/HOME(.cache) no armazenamento interno:" | tee -a "$LOG_FILE"
apt-get clean 2>/dev/null || true
rm -rf "$PREFIX/tmp/"* "$HOME/.cache/"* 2>/dev/null || true
ESPACO_LIVRE=$(df -h "$PREFIX" 2>/dev/null | awk 'NR==2 {print $4}')
MEM_LIVRE=$(awk '/MemAvailable/ {print $2 " kB"}' /proc/meminfo 2>/dev/null || echo "indisponivel")

# 4. CHECAGEM DE APK SHIZUKU (SEM ACESSO A /data/local/tmp)
SHIZUKU_APK=$(pm path moe.shizuku.privileged.api 2>/dev/null | sed 's/^package://' | head -n 1 || true)
SHIZUKU_STATUS="APK_NAO_DETECTADO_OU_BLOQUEADO"
if [ -n "$SHIZUKU_APK" ] && [ -r "$SHIZUKU_APK" ]; then
  SHIZUKU_STATUS="APK_LEGIVEL:$SHIZUKU_APK"
fi

# 5. SINCRONIZACAO DO ESTADO JSON
cat << JSON > "$DB_FILE"
{
  "sistema": "Vortex",
  "versao": "4.1",
  "ambiente": "TERMUX",
  "timestamp": "$TIMESTAMP",
  "modo_auditoria": "NATIVO_SEM_RISH",
  "shizuku_status": "$SHIZUKU_STATUS",
  "telemetria": {
    "loadavg": "$LOAD_AVG",
    "mem_available": "$MEM_LIVRE",
    "espaco_livre_prefix": "$ESPACO_LIVRE"
  },
  "log_referencia": "$LOG_FILE"
}
JSON

echo "[4/4] Concluido. Estado salvo em $DB_FILE | Espaco livre: $ESPACO_LIVRE | RAM disponivel: $MEM_LIVRE" | tee -a "$LOG_FILE"

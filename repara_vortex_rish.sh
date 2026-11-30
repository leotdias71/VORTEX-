#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail

BASE_DIR="$PREFIX/opt/sistema_comercial"
DB_FILE="$BASE_DIR/vortex_db.json"
LOG_FILE="$BASE_DIR/diagnostico_rish.log"
RISH_BIN="$PREFIX/bin/rish"
TIMESTAMP=$(date -Iseconds)

echo "=== [VORTEX_APDVE_RISH_REPARO] | $TIMESTAMP ===" | tee "$LOG_FILE"

# 1. CRIA WRAPPER PADRAO DO RISH SE AINDA NAO EXISTIR
if [ ! -x "$RISH_BIN" ]; then
  cat << 'RISH_EOF' > "$RISH_BIN"
#!/data/data/com.termux/files/usr/bin/sh
DEX_PATH="/data/local/tmp/rish_shizuku.dex"
if [ ! -f "$DEX_PATH" ]; then
  echo "[AVISO] $DEX_PATH ausente. Inicie o Shizuku via Depuracao sem fio ou extraia o rish_shizuku.dex." >&2
  exit 127
fi
CLASSPATH="$DEX_PATH" /system/bin/app_process /data/local/tmp moe.shizuku.server.ShizukuServiceShell "$@"
RISH_EOF
  chmod +x "$RISH_BIN"
  echo "[OK] Wrapper criado em $RISH_BIN" | tee -a "$LOG_FILE"
fi

# 2. VERIFICA SE RISH RESPONDE OU ATIVA MODO FALLBACK AUTONOMO
MODO_EXECUCAO="AUTONOMO_SEM_RISH"
if rish -c "id" >/dev/null 2>&1; then
  MODO_EXECUCAO="RISH_SHIZUKU_ATIVO"
  echo "[OK] Ponte Shizuku (rish) ativa." | tee -a "$LOG_FILE"
else
  echo "[ALERTA] Shizuku/rish ainda nao autenticado via Depuracao sem fio. Executando auditoria local via procfs/ps." | tee -a "$LOG_FILE"
  ps -eo pid,ppid,pcpu,pmem,comm --sort=-pcpu | head -n 15 | tee -a "$LOG_FILE"
  awk 'NR>1 {print $2 " -> " $3 " [ST:" $4 "]"}' /proc/net/tcp /proc/net/tcp6 2>/dev/null | head -n 20 | tee -a "$LOG_FILE" || true
fi

# 3. SINCRONIZACAO DE ESTADO JSON
cat << JSON > "$DB_FILE"
{
  "sistema": "Vortex",
  "versao": "4.1",
  "ambiente": "TERMUX",
  "timestamp": "$TIMESTAMP",
  "modo_execucao": "$MODO_EXECUCAO",
  "rish_path": "$RISH_BIN",
  "log_referencia": "$LOG_FILE"
}
JSON

echo "[CONCLUIDO] Estado gravado em $DB_FILE (modo: $MODO_EXECUCAO)" | tee -a "$LOG_FILE"

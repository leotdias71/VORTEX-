#!/bin/bash
BASE_DIR="$PREFIX/opt/sistema_comercial"
AOSTJ_SCRIPT="$BASE_DIR/bin/aostj_sec.sh"
LOG_FILE="$BASE_DIR/logs/execution_audit.log"

if [ -z "$1" ]; then
    echo "Uso: vortex_exec <caminho_do_script_ou_comando> [argumentos...]"
    exit 1
fi

echo "[VORTEX_EXEC] $(date '+%Y-%m-%d %H:%M:%S') - Validando integridade via AOSTJ..." >> "$LOG_FILE"

# Executa auditoria do AOSTJ
bash "$AOSTJ_SCRIPT" > /dev/null 2>&1
AOSTJ_STATUS=$?

if [ $AOSTJ_STATUS -ne 0 ]; then
    echo "[ERRO CRÍTICO] Trava de segurança AOSTJ ativada. Execução abortada para: $1" | tee -a "$LOG_FILE"
    exit 1
fi

echo "[VORTEX_EXEC] Integridade confirmada. Executando: $@" >> "$LOG_FILE"
"$@"

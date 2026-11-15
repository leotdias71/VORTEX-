#!/bin/bash
LOG_DIR="$PREFIX/opt/sistema_comercial/logs"
REPORT_FILE="$LOG_DIR/apdve_diagnostic.log"
mkdir -p "$LOG_DIR"

echo "[APDVE] Iniciando varredura de integridade..." | tee -a "$REPORT_FILE"

for logfile in "$LOG_DIR"/*.log; do
    [ -e "$logfile" ] || continue
    [ "$logfile" == "$REPORT_FILE" ] && continue
    
    ERRORS=$(grep -iE "error|fail|exception|fatal" "$logfile")
    if [ -n "$ERRORS" ]; then
        echo "=== [APDVE DIAGNÓSTICO: $logfile] ===" >> "$REPORT_FILE"
        echo "$ERRORS" >> "$REPORT_FILE"
        echo "Status: ERRO DETECTADO - AÇÃO NECESSÁRIA" >> "$REPORT_FILE"
    else
        echo "=== [APDVE DIAGNÓSTICO: $logfile] STATUS: OK ===" >> "$REPORT_FILE"
    fi
done

echo "[APDVE] Varredura concluída às $(date '+%Y-%m-%d %H:%M:%S')" | tee -a "$REPORT_FILE"

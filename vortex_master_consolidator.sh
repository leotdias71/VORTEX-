#!/data/data/com.termux/files/usr/bin/bash
TARGET_DIR="$PREFIX/opt/sistema_comercial"
LOG_FILE="$TARGET_DIR/master_execution.log"
mkdir -p "$TARGET_DIR" && cd "$TARGET_DIR" || exit 1
echo "=== [VORTEX v4.1] Executando Consolidação Mestra ===" | tee "$LOG_FILE"
for module in kwai_extractor.py geomancia_engine.py run_pipeline.sh vortex_agent_daemon.sh; do
    if [ -f "$module" ]; then
        echo " [OK] Módulo $module preservado." | tee -a "$LOG_FILE"
    else
        echo " [ERRO] Módulo $module ausente. Executando restauração..." | tee -a "$LOG_FILE"
        [ -f "fixa_ambiente.sh" ] && bash fixa_ambiente.sh
    fi
done
chmod +x *.sh *.py 2>/dev/null
bash vortex_agent_daemon.sh >> "$LOG_FILE" 2>&1
bash run_pipeline.sh >> "$LOG_FILE" 2>&1
echo "=== [CONSOLIDAÇÃO CONCLUÍDA] Todos os processos ativos. ===" | tee -a "$LOG_FILE"

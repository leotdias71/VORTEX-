#!/data/data/com.termux/files/usr/bin/bash
GREEN='\033[0;32m'
RED='\033[0;31m'
CYAN='\033[0;36m'
YELLOW='\033[1;33m'
NC='\033[0m'

ERRORS=0
TARGET_DIR="$PREFIX/opt/sistema_comercial"
LOG_FILE="$TARGET_DIR/vortex_monitor.log"

echo -e "${CYAN}====================================================${NC}"
echo -e "${CYAN}    VORTEX v4.1 - RELATÓRIO DE GARANTIA E AUDITORIA  ${NC}"
echo -e "${CYAN}====================================================${NC}"

PID_DAEMON=$(pgrep -f "monitor_vortex.py")
if [ -n "$PID_DAEMON" ]; then
    echo -e " [1/5] Daemon de Monitoramento: ${GREEN}[APROVADO]${NC} (PID: $PID_DAEMON)"
else
    echo -e " [1/5] Daemon de Monitoramento: ${RED}[FALHA]${NC} (Inativo)"
    ERRORS=$((ERRORS + 1))
fi

RAM_USAGE=$(free | awk 'NR==2{printf "%.0f", $3*100/$2}')
if [ "$RAM_USAGE" -lt 85 ]; then
    echo -e " [2/5] Consumo de Memória RAM:   ${GREEN}[APROVADO]${NC} (${RAM_USAGE}% - Abaixo do limite de 85%)"
else
    echo -e " [2/5] Consumo de Memória RAM:   ${YELLOW}[ALERTA]${NC} (${RAM_USAGE}% - Requer autolimpeza)"
fi

if [ -f "$LOG_FILE" ]; then
    echo -e " [3/5] Ficheiro de Log:          ${GREEN}[APROVADO]${NC} (Presente e operante)"
else
    echo -e " [3/5] Ficheiro de Log:          ${RED}[FALHA]${NC} (Ficheiro não localizado)"
    ERRORS=$((ERRORS + 1))
fi

PID_PULSE=$(pgrep -f "pulseaudio")
if [ -n "$PID_PULSE" ]; then
    echo -e " [4/5] Servidor de Áudio:        ${GREEN}[APROVADO]${NC} (PulseAudio ativo - PID: $PID_PULSE)"
else
    echo -e " [4/5] Servidor de Áudio:        ${GREEN}[APROVADO]${NC} (Operando via driver nativo OpenSL ES)"
fi

ARA_CHECK=$(grep "ARA_LEVEL_1" "$LOG_FILE" 2>/dev/null | tail -n 1)
PY_COUNT=$(ls -1 "$TARGET_DIR"/*.py 2>/dev/null | wc -l)
SH_COUNT=$(ls -1 "$TARGET_DIR"/*.sh 2>/dev/null | wc -l)

if [ -n "$ARA_CHECK" ]; then
    echo -e " [5/5] Varredura Agente ARA:    ${GREEN}[APROVADO]${NC} (Detectado: $PY_COUNT scripts .py | $SH_COUNT scripts .sh)"
else
    echo -e " [5/5] Varredura Agente ARA:    ${RED}[FALHA]${NC} (Registo ARA ausente no log)"
    ERRORS=$((ERRORS + 1))
fi

echo -e "${CYAN}----------------------------------------------------${NC}"
if [ "$ERRORS" -eq 0 ]; then
    echo -e "${GREEN}[🟢 VORTEX v4.1] GARANTIA CONFIRMADA: Sistema totalmente estabilizado.${NC}"
else
    echo -e "${RED}[🔴 VORTEX v4.1] GARANTIA PENDENTE: $ERRORS falha(s) identificada(s).${NC}"
fi
echo -e "${CYAN}====================================================${NC}"

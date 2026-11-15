#!/data/data/com.termux/files/usr/bin/bash
LOG_FILE="$PREFIX/opt/sistema_comercial/vortex_monitor.log"
GREEN='\033[0;32m'
RED='\033[0;31m'
CYAN='\033[0;36m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${CYAN}====================================================${NC}"
echo -e "${CYAN}      VORTEX v4.1 - PAINEL DE STATUS DO SISTEMA     ${NC}"
echo -e "${CYAN}====================================================${NC}"

PID=$(pgrep -f "monitor_vortex.py")
if [ -n "$PID" ]; then
    echo -e "Status Daemon:   ${GREEN}[ATIVO]${NC} (PID: $PID)"
else
    echo -e "Status Daemon:   ${RED}[INATIVO]${NC}"
fi

RAM_INFO=$(free -m 2>/dev/null | awk 'NR==2{printf "Usada: %sMB / Total: %sMB (%.2f%%)", $3, $2, $3*100/$2}')
echo -e "Memória RAM:     $RAM_INFO"

DISK_INFO=$(df -h $PREFIX | awk 'NR==2{print $3 " / " $2 " (" $5 " usado)"}')
echo -e "Armazenamento:   $DISK_INFO"

echo -e "${CYAN}----------------------------------------------------${NC}"
echo -e "${YELLOW}[ÚLTIMAS ENTRADAS DO LOG DE AUDITORIA]${NC}"

if [ -f "$LOG_FILE" ]; then
    tail -n 5 "$LOG_FILE" | while read -r line; do
        echo -e "  ${CYAN}•${NC} $line"
    done
else
    echo -e "  ${RED}Arquivo de log não encontrado em: $LOG_FILE${NC}"
fi

echo -e "${CYAN}====================================================${NC}"

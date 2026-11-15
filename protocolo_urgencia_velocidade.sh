#!/data/data/com.termux/files/usr/bin/bash
GREEN='\033[0;32m'
CYAN='\033[0;36m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

TARGET_DIR="$PREFIX/opt/sistema_comercial"

echo -e "${CYAN}====================================================${NC}"
echo -e "${CYAN}   VORTEX v4.1 - PROTOCOLO DE URGÊNCIA E VELOCIDADE  ${NC}"
echo -e "${CYAN}====================================================${NC}"

rm -rf $PREFIX/tmp/* 2>/dev/null
rm -rf ~/.cache/* 2>/dev/null
pkg clean 2>/dev/null
apt-get clean -y 2>/dev/null

find "$TARGET_DIR" -type f -name "*.log" -size +1M -exec gzip -9 {} \; 2>/dev/null

python3 -O -m compileall -q "$TARGET_DIR" 2>/dev/null

pkill -f "monitor_vortex.py" 2>/dev/null
nohup python3 -O "$TARGET_DIR/monitor_vortex.py" > /dev/null 2>&1 &

PID_DAEMON=$(pgrep -f "monitor_vortex.py")
if [ -n "$PID_DAEMON" ]; then
    renice -n -10 -p "$PID_DAEMON" 2>/dev/null
    echo -e "  • Daemon reativado e otimizado com sucesso ${GREEN}(PID: $PID_DAEMON | Prioridade Elevada)${NC}"
else
    echo -e "  • ${RED}[!] Falha ao identificar PID do Daemon para elevação de prioridade.${NC}"
fi

echo -e "${CYAN}[5/5] Executando verificação de velocidade e integridade...${NC}"
echo -e "${CYAN}====================================================${NC}"
"$TARGET_DIR/status_vortex.sh"

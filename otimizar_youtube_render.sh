#!/data/data/com.termux/files/usr/bin/bash
GREEN='\033[0;32m'
CYAN='\033[0;36m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${CYAN}[🟢 VORTEX v4.1] Executando Otimização de Fluidificação da Tela e YouTube...${NC}"

rm -rf $PREFIX/tmp/* 2>/dev/null
rm -rf ~/.cache/* 2>/dev/null
find $PREFIX/ -type f -name "*.pyc" -delete 2>/dev/null

killall -9 logcat 2>/dev/null

pkg clean 2>/dev/null
apt-get clean -y 2>/dev/null

pkill -f "monitor_vortex.py" 2>/dev/null
nohup python3 $PREFIX/opt/sistema_comercial/monitor_vortex.py > /dev/null 2>&1 &

echo -e "${GREEN}[🟢 VORTEX v4.1] Otimização concluída.${NC}"

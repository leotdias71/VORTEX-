#!/data/data/com.termux/files/usr/bin/bash
GREEN='\033[0;32m'
CYAN='\033[0;36m'
RED='\033[0;31m'
NC='\033[0m'

echo -e "${CYAN}[🟢 VORTEX v4.1] Iniciando Otimização Extrema e Compressão Profunda...${NC}"

pkill -f "python3" 2>/dev/null
pkill -9 -f "idle" 2>/dev/null

mkdir -p $PREFIX/opt/sistema_comercial/backup_logs/
find $PREFIX/opt/sistema_comercial/ -type f -name "*.log" -size +1M -exec gzip -9 {} \; 2>/dev/null

apt-get clean -y 2>/dev/null
pkg clean 2>/dev/null
rm -rf $PREFIX/tmp/* 2>/dev/null
rm -rf ~/.cache/* 2>/dev/null
find $PREFIX/ -type f -name "*.pyc" -delete 2>/dev/null
find $PREFIX/ -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null

killall -9 logcat 2>/dev/null

nohup python3 $PREFIX/opt/sistema_comercial/monitor_vortex.py > /dev/null 2>&1 &

echo -e "${GREEN}[🟢 VORTEX v4.1] Otimização concluída com sucesso.${NC}"

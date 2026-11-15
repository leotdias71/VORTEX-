#!/data/data/com.termux/files/usr/bin/bash
GREEN='\033[0;32m'
RED='\033[0;31m'
CYAN='\033[0;36m'
YELLOW='\033[1;33m'
NC='\033[0m'

TARGET_DIR="$PREFIX/opt/sistema_comercial"

echo -e "${CYAN}[🟢 VORTEX v4.1] Encerrando processo em memória antigo e recarregando Daemon...${NC}"

pkill -9 -f "monitor_vortex.py" 2>/dev/null
sleep 1

nohup python3 "$TARGET_DIR/monitor_vortex.py" > /dev/null 2>&1 &

echo -e "${CYAN}[🟢 VORTEX v4.1] Aguardando 3 segundos para sincronização inicial do log...${NC}"
sleep 3

"$TARGET_DIR/validar_sistema.sh"

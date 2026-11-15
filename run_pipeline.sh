#!/data/data/com.termux/files/usr/bin/bash
DIR="$PREFIX/opt/sistema_comercial"
cd "$DIR" || exit 1
echo "=== [VORTEX v4.1] 1. Executando Auditoria de URLs/Kwai ==="
python3 geomancia_engine.py | python3 vortex_table_formatter.py
echo "=== [VORTEX v4.1] 2. Executando Auditoria GRC / LGPD ==="
python3 vortex_grc_auditoria.py | python3 vortex_table_formatter.py
echo "=== [VORTEX v4.1] 3. Executando Monitor Defensivo de Portas ==="
python3 vortex_net_scanner.py | python3 vortex_table_formatter.py

#!/usr/bin/env bash
# Path: $PREFIX/opt/sistema_comercial/vortex_master_pipeline.sh

set -euo pipefail
BASE_DIR="$PREFIX/opt/sistema_comercial"

echo "=== [VORTEX v4.1 - ARRANQUE E SUÍTE DE AUDITORIA COMPLETA] ==="

# 1. Garantir Daemons Ativos
if ! pgrep -f "vortex_bridge_daemon.py" > /dev/null; then
    python3 "$BASE_DIR/vortex_bridge_daemon.py" &
fi

if ! pgrep -f "vortex_zstd_monitor.py" > /dev/null; then
    python3 "$BASE_DIR/vortex_zstd_monitor.py" &
fi

# 2. Auditoria de Hardware e Subsistema
python3 "$BASE_DIR/vortex_resource_audit.py"
python3 "$BASE_DIR/vortex_sys_audit.py"

# 3. Auditoria de Agendamentos (Cron)
python3 "$BASE_DIR/vortex_cron_audit.py"

# 4. Auditoria de Redes e Seguranca
python3 "$BASE_DIR/vortex_socket_audit.py"
python3 "$BASE_DIR/vortex_net_scanner.py"
python3 "$BASE_DIR/vortex_perm_audit.py"
python3 "$BASE_DIR/vortex_report_sec.py"

# 5. Gerar Relatorio Executivo Comercial
echo "[+] A gerar relatorio executivo para apresentacao..."
python3 "$BASE_DIR/vortex_report_exporter.py"

# 6. Painel de Estado
if [ -f "$BASE_DIR/vortex_status.sh" ]; then
    "$BASE_DIR/vortex_status.sh"
fi

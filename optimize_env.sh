#!/data/data/com.termux/files/usr/bin/bash

echo "=== [VORTEX v4.1] OTIMIZAÇÃO DE AMBIENTE E CPU ==="

# 1. Limpeza de processos zumbis ou orfãos no Termux
echo "[+] Encerrando processos Python/Bash ociosos..."
pkill -f "python.*idle" 2>/dev/null || true

# 2. Execução da auditoria via script Python
if [ -f "$PREFIX/opt/sistema_comercial/monitor_cpu.py" ]; then
    echo "[+] Executando auditoria contínua Python..."
    python $PREFIX/opt/sistema_comercial/monitor_cpu.py
else
    echo "[-] Script monitor_cpu.py não encontrado. Crie o arquivo antes de prosseguir."
fi

# 3. Exibição do resumo de carga
echo -e "\n--- [RESUMO DE CARGA DA CPU] ---"
uptime


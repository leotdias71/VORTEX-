#!/data/data/com.termux/files/usr/bin/bash

echo "=== DIAGNÓSTICO DE CPU E RECURSOS DE SISTEMA ==="
date

# 1. Atualização e instalação de dependências essenciais
pkg install -y procps htop sysstat top 2>/dev/null

# 2. Varredura da carga de CPU e Média de Carga (Load Average)
echo -e "\n--- [CARGA DE CPU E LOAD AVERAGE] ---"
uptime

# 3. Top 10 Processos com maior consumo de CPU
echo -e "\n--- [TOP 10 PROCESSOS POR CONSUMO DE CPU] ---"
ps aux --sort=-%cpu | head -n 11

# 4. Uso de Memória RAM e Swap
echo -e "\n--- [MEMÓRIA E SWAP] ---"
free -h

# 5. Status da Interface / Termux Display
echo -e "\n--- [VARIÁVEIS DE AMBIENTE DA INTERFACE] ---"
env | grep -E 'DISPLAY|TERM|SHELL|PREFIX'

echo -e "\n=== FIM DO DIAGNÓSTICO ==="

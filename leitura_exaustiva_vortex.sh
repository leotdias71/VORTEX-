#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail

BASE_DIR="$PREFIX/opt/sistema_comercial"
LOG_URGENCIA="$BASE_DIR/urgencia_varredura.log"
DB_JSON="$BASE_DIR/vortex_db.json"
RELATORIO_TXT="$BASE_DIR/relatorio_exaustivo_sistema.txt"

echo "=== [INICIO DA LEITURA EXAUSTIVA DO SISTEMA VORTEX] ==="
echo "Diretorio base inspecionado: $BASE_DIR"
echo ""

echo "--- [1] CONTEUDO COMPLETO DO LOG DE URGENCIA ($LOG_URGENCIA) ---"
echo "Explicacao: Exibe todas as linhas registradas na ultima execucao de urgencia_malware_vortex.sh (CPU, soquetes, arquivos 24h e veredito final)."
if [ -f "$LOG_URGENCIA" ]; then
  cat "$LOG_URGENCIA"
else
  echo "Arquivo $LOG_URGENCIA ainda nao encontrado neste diretorio."
fi
echo ""

echo "--- [2] ESTADO ESTRUTURADO ATUAL EM JSON ($DB_JSON) ---"
echo "Explicacao: Mostra o arquivo JSON sincronizado que guarda o ultimo estado consolidado do modulo Vortex."
if [ -f "$DB_JSON" ]; then
  cat "$DB_JSON"
else
  echo "Arquivo $DB_JSON ainda nao encontrado neste diretorio."
fi
echo ""

echo "--- [3] LEITURA AO VIVO DE CPU, MEMORIA E SOQUETES ---"
echo "Explicacao: Consulta /proc/loadavg (carga da CPU), /proc/meminfo (RAM disponivel em kB) e /proc/net/tcp (contagem de linhas de soquetes TCP)."
LOAD_ATUAL=$(cat /proc/loadavg 2>/dev/null || echo "indisponivel")
MEM_DISPONIVEL=$(awk '/MemAvailable/ {print $2 " kB"}' /proc/meminfo 2>/dev/null || echo "indisponivel")
TCP_LINHAS=$(awk 'NR>1 {c++} END {print c+0}' /proc/net/tcp 2>/dev/null || echo "0")
echo "Load average atual (1m 5m 15m): $LOAD_ATUAL"
echo "Memoria RAM disponivel (MemAvailable): $MEM_DISPONIVEL"
echo "Entradas na tabela /proc/net/tcp (excluindo cabecalho): $TCP_LINHAS"
echo ""

echo "--- [4] GRAVACAO DO RELATORIO LEGIVEL ($RELATORIO_TXT) ---"
echo "Explicacao: Salva uma copia consolidada em texto puro em $RELATORIO_TXT para que voce possa reler quando quiser sem rodar nova varredura pesada."
{
  echo "DATA_LEITURA=$(date -Iseconds)"
  echo "LOAD_AVG=$LOAD_ATUAL"
  echo "MEM_AVAILABLE=$MEM_DISPONIVEL"
  echo "TCP_ENTRIES=$TCP_LINHAS"
  echo "DB_JSON_PATH=$DB_JSON"
  echo "LOG_URGENCIA_PATH=$LOG_URGENCIA"
} > "$RELATORIO_TXT"
echo "Relatorio gravado em: $RELATORIO_TXT"

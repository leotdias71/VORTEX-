#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail

BASE_DIR="$PREFIX/opt/sistema_comercial"
DB_FILE="$BASE_DIR/vortex_db.json"
DIC_FILE="$BASE_DIR/dicionario_leitura_sistema.txt"
TIMESTAMP=$(date -Iseconds)

cat << 'TXT' > "$DIC_FILE"
[DICIONARIO DE LEITURA DO SISTEMA - VORTEX v4.1 / TERMUX]
- PID: Identificador numerico do processo em execucao.
- PPID: Identificador do processo pai que gerou o processo atual.
- %CPU: Percentual de uso de CPU daquele processo no momento da leitura.
- %MEM: Percentual de memoria RAM consumido por aquele processo.
- COMMAND: Nome ou caminho do executavel/script em execucao.
- Load (1m): Media de demanda da CPU no ultimo minuto; compare com o numero de nucleos (Cores).
- MemAvailable / kB: Memoria RAM disponivel em kilobytes para o sistema e apps sem engasgos severos.
- TCP Ativos / Listen: Fluxos TCP ativos versus portas em estado de escuta (LISTEN = 0A).
- Arquivos 24h: Arquivos executaveis, scripts ou pacotes alterados nas ultimas 24 horas nos diretorios verificados.
TXT

cat << JSON > "$DB_FILE"
{
  "sistema": "Vortex",
  "versao": "4.1",
  "ambiente": "TERMUX",
  "modulo": "dicionario_leitura_vortex",
  "timestamp": "$TIMESTAMP",
  "dicionario_referencia": "$DIC_FILE"
}
JSON

echo "=== [DICIONARIO DE LEITURA GRAVADO EM $DIC_FILE] ==="
cat "$DIC_FILE"

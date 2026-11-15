#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail

DIR="$PREFIX/opt/sistema_comercial"
VAL="$DIR/integrity_checker"

if [ "$#" -lt 1 ]; then
    echo "Uso: $0 <arquivo_ou_diretorio_para_comprimir>"
    exit 1
fi

TARGET="$1"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
ARCHIVE_NAME="vortex_backup_${TIMESTAMP}.tar.zst"

echo "[1/4] Calculando hash SHA-256 original do alvo..."
if [ -d "$TARGET" ]; then
    ORIG_HASH=$(tar -cf - "$TARGET" | "$VAL" --hash /dev/stdin)
else
    ORIG_HASH=$("$VAL" --hash "$TARGET")
fi
echo "Hash de Origem: $ORIG_HASH"

echo "[2/4] Executando compressao Zstandard Nivel 19 Ultra Multi-Threaded..."
tar -cf - "$TARGET" | zstd -19 -T0 --long=31 -o "$ARCHIVE_NAME"

echo "[3/4] Descomprimindo em buffer seguro para auditoria bit-a-bit..."
DECOMP_HASH=$(zstd -dc "$ARCHIVE_NAME" | "$VAL" --hash /dev/stdin)

echo "[4/4] Validando integridade no motor C++..."
if [ "$ORIG_HASH" = "$DECOMP_HASH" ]; then
    echo "=========================================================="
    echo " GARANTIA ABSOLUTA DE INTEGRIDADE CONFIRMADA (0% PERDA)"
    echo " Arquivo de Saída: $DIR/$ARCHIVE_NAME"
    echo " Taxa de Compressão:"
    ls -lh "$ARCHIVE_NAME"
    echo "=========================================================="
else
    echo "[ERRO GRAVE] FALHA NA VERIFICACAO DE DADOS. ARQUIVO DESCARTADO."
    rm -f "$ARCHIVE_NAME"
    exit 1
fi

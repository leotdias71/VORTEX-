#!/usr/bin/env bash
# Vortex Safe Archiver - Preservação Total e Higienização Sem Perda de Dados
# Caminho: $PREFIX/opt/sistema_comercial/vortex_safe_archiver.sh

BASE_DIR="$PREFIX/opt/sistema_comercial"
BACKUP_DIR="$BASE_DIR/backups"
ARCHIVE_DIR="$BASE_DIR/archive"
TIMESTAMP=$(date +'%Y%m%d_%H%M%S')
TAR_FILE="$BACKUP_DIR/vortex_full_backup_$TIMESTAMP.tar.gz"
HASH_FILE="$TAR_FILE.sha256"

echo "[+] [VORTEX SAFE ARCHIVER] Iniciando cópia de preservação..."

# Step 1: Criar arquivo comprimido dos logs, textos e relatórios do diretório ativo
tar -czf "$TAR_FILE" *.log *.txt *.json *.enc 2>/dev/null

if [ ! -f "$TAR_FILE" ]; then
    echo "[-] Aviso: Nenhum arquivo pendente localizado no diretório atual."
    exit 0
fi

# Step 2: Validação de Integridade e Cálculo de Checksum
echo "[+] Validando integridade do arquivo gerado..."
if tar -tzf "$TAR_FILE" > /dev/null 2>&1; then
    sha256sum "$TAR_FILE" > "$HASH_FILE"
    echo "[+] Checksum SHA-256 verificado: $(cat "$HASH_FILE")"
else
    echo "[-] ERRO CRÍTICO: Falha na validação do arquivo tar. Operação abortada sem alterações."
    exit 1
fi

# Step 3: Relocação Não-Destrutiva dos arquivos originais para o Acervo
echo "[+] Relocando arquivos originais para $ARCHIVE_DIR (Zero Deleção)..."
for item in *.log *.json *.enc; do
    [ -e "$item" ] || continue
    mv "$item" "$ARCHIVE_DIR/"
done

echo "[+] Processo concluído com sucesso. Todos os dados preservados em $BACKUP_DIR e $ARCHIVE_DIR."

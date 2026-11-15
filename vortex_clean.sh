#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail

# Sync de arquivos para limpar o buffer de gravação do eMMC 5.1
sync

# Limpeza de cache de aplicativos e temporários orfãos
rm -rf ~/.cache/* 2>/dev/null || true
rm -rf "$TMPDIR"/* 2>/dev/null || true
find $PREFIX/tmp -type f -delete 2>/dev/null || true

# Priorização de threads no processador Unisoc T603
renice -n -10 -p $$ 2>/dev/null || true

echo "=== LIMPEZA DE BUFFER E MEMÓRIA CONCLUÍDA NO TERMUX ==="

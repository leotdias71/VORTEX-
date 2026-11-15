#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail
sync
rm -rf ~/.cache/* 2>/dev/null || true
rm -rf "${TMPDIR:-$PREFIX/tmp}"/* 2>/dev/null || true
renice -n -10 -p $$ 2>/dev/null || true
echo "=== MANUTENÇÃO DE RAM E CPU EXECUTADA COM SUCESSO ==="

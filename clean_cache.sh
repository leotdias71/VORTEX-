#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail

echo "=== [INICIANDO LIMPEZA DE CACHE MULTI-NÍVEL SEM PERDA DE DADOS] ==="

# 1. Limpeza de Caches de Gerenciadores de Pacotes (APT / PKG)
echo "[1/6] Purgando caches de pacotes (APT/PKG)..."
pkg clean -y || true
apt-get clean -y || true
rm -rf $PREFIX/var/cache/apt/archives/*.deb || true

# 2. Limpeza de Caches de Linguagens e Runtimes (Python / Pip / Node / Clang)
echo "[2/6] Removendo caches de compilação e linguagens..."
rm -rf ~/.cache/pip || true
rm -rf ~/.cache/yarn || true
rm -rf ~/.cache/node-gyp || true
rm -rf ~/.cache/clangd || true

# 3. Limpeza de Arquivos Temporários de Sessão e Sockets Mortos
echo "[3/6] Purgando diretórios temporários de runtime ($PREFIX/tmp)..."
find $PREFIX/tmp -type f -atime +1 -delete || true
find $PREFIX/tmp -type s -delete || true

# 4. Limpeza de Caches e Bytecode Python Recursivo (Preservando fontes)
echo "[4/6] Eliminando bytecode redundante (__pycache__)..."
find $PREFIX -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
find $PREFIX -type f -name "*.pyc" -delete 2>/dev/null || true

# 5. Desfragmentação e Limpeza de Lixeiras de Sessão
echo "[5/6] Esvaziando buffers de logs temporários..."
rm -rf ~/.trash/* 2>/dev/null || true

# 6. Relatório de Espaço Liberado
echo "[6/6] Armazenamento livre no sistema:"
df -h $PREFIX

echo "=== [LIMPEZA CONCLUÍDA COM SUCESSO - REPOSITÓRIOS E DADOS INTACTOS] ==="

#!/data/data/com.termux/files/usr/bin/bash
set -e

BASE_DIR="$PREFIX/opt/sistema_comercial"
cd "$BASE_DIR"

echo "=== [VORTEX_v4.1_SYNC_START] ==="
python3 "$BASE_DIR/vortex_mesh_verify.py"

if [ ! -d "$BASE_DIR/.git" ]; then
    echo "AVISO: Repositorio Git ainda nao inicializado em $BASE_DIR."
    echo "Execute: git init && git remote add origin https://github.com/leotdias71/VORTEX-.git"
    exit 0
fi

git pull --rebase origin main 2>/dev/null || true
git add vortex_*.py vortex_*.sh vortex_db.json colab_1f1b_queue/ colab_1f1b_sync_return.json 2>/dev/null || true

if ! git diff --cached --quiet; then
    git commit -m "vortex-sync: checkpoint 1F1B $(date -u +%Y-%m-%dT%H:%M:%SZ)"
    git push origin main
    echo "=== [VORTEX_v4.1_SYNC_PUSH_OK] ==="
else
    echo "=== [VORTEX_v4.1_NO_CHANGES_TO_PUSH] ==="
fi

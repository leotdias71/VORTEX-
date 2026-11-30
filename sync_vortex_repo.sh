#!/data/data/com.termux/files/usr/bin/bash
echo "=== [VORTEX v4.1: SINCRONIZACAO GIT - leotdias71/VORTEX-] ==="

WORK_DIR="$PREFIX/opt/sistema_comercial/repo_vortex"
REPO_URL="https://github.com/leotdias71/VORTEX-.git"

if [ ! -d "$WORK_DIR/.git" ]; then
    git clone "$REPO_URL" "$WORK_DIR" || { echo "[ERRO] Falha no git clone."; exit 1; }
else
    git -C "$WORK_DIR" pull --ff-only || echo "[AVISO] Pull nao aplicado; verifique estado local."
fi

mkdir -p "$WORK_DIR/notebooks" "$WORK_DIR/state"

if [ -f "$PREFIX/opt/sistema_comercial/notebooks/vortex_colab_bridge.ipynb" ]; then
    cp "$PREFIX/opt/sistema_comercial/notebooks/vortex_colab_bridge.ipynb" "$WORK_DIR/notebooks/"
fi

if [ -f "$PREFIX/opt/sistema_comercial/vortex_db.json" ]; then
    cp "$PREFIX/opt/sistema_comercial/vortex_db.json" "$WORK_DIR/state/"
fi

git -C "$WORK_DIR" add .
git -C "$WORK_DIR" commit -m "vortex v4.1: sync notebook bridge e vortex_db.json" || echo "[INFO] Sem alteracoes novas para commit."
echo "Para enviar ao remoto, execute:"
echo "git -C \"$WORK_DIR\" push origin HEAD"

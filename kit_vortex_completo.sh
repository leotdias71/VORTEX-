#!/data/data/com.termux/files/usr/bin/bash
echo "=== [VORTEX v4.1: CONSOLIDACAO DE KIT E ENVIO PARA leotdias71/VORTEX-] ==="

# 1. Correcao segura do pip via gerenciador do Termux + venv isolado
pkg install -y python-pip
python -m venv $PREFIX/opt/sistema_comercial/venv_vortex
$PREFIX/opt/sistema_comercial/venv_vortex/bin/pip install --no-input ipykernel jupyter_client || echo "[INFO] Ambiente venv_vortex pronto."

# 2. Geracao do estado oficial em JSON
cat << 'JSONEOF' > $PREFIX/opt/sistema_comercial/vortex_db.json
{
  "sistema": "Vortex",
  "versao": "4.1",
  "orquestrador": "GEMINI",
  "ambiente_local": "TERMUX",
  "ambiente_remoto": "GOOGLE_COLAB",
  "caminho_persistencia": "$PREFIX/opt/sistema_comercial/",
  "repositorio": "https://github.com/leotdias71/VORTEX-.git",
  "artefatos": [
    "otimiza_vortex.sh",
    "corrigir_pip_e_sync.sh",
    "sync_vortex_repo.sh",
    "kit_vortex_completo.sh",
    "notebooks/vortex_colab_bridge.ipynb"
  ]
}
JSONEOF

# 3. Geracao do notebook base para o Colab
cat << 'NBEOF' > $PREFIX/opt/sistema_comercial/notebooks/vortex_colab_bridge.ipynb
{
 "cells": [
  {
   "cell_type": "code",
   "execution_count": null,
   "metadata": {},
   "outputs": [],
   "source": [
    "import os, subprocess\n",
    "REPO_URL = \"https://github.com/leotdias71/VORTEX-.git\"\n",
    "DEST_DIR = \"/content/VORTEX-\"\n",
    "if not os.path.exists(DEST_DIR):\n",
    "    subprocess.run([\"git\", \"clone\", \"--depth\", \"1\", REPO_URL, DEST_DIR], check=False)\n",
    "else:\n",
    "    subprocess.run([\"git\", \"-C\", DEST_DIR, \"pull\", \"--ff-only\"], check=False)\n",
    "print(\"Kit VORTEX sincronizado em:\", DEST_DIR)"
   ]
  }
 ],
 "metadata": {
  "kernelspec": {
   "display_name": "Python 3",
   "language": "python",
   "name": "python3"
  },
  "language_info": {
   "name": "python",
   "version": "3.10.0"
  }
 },
 "nbformat": 4,
 "nbformat_minor": 4
}
NBEOF

# 4. Sincronizacao e push para o repositorio leotdias71/VORTEX-
WORK_DIR="$PREFIX/opt/sistema_comercial/repo_vortex"
REPO_URL="https://github.com/leotdias71/VORTEX-.git"

if [ ! -d "$WORK_DIR/.git" ]; then
    git clone "$REPO_URL" "$WORK_DIR"
else
    git -C "$WORK_DIR" pull --ff-only || true
fi

mkdir -p "$WORK_DIR/notebooks" "$WORK_DIR/state" "$WORK_DIR/scripts"
cp "$PREFIX/opt/sistema_comercial/notebooks/vortex_colab_bridge.ipynb" "$WORK_DIR/notebooks/"
cp "$PREFIX/opt/sistema_comercial/vortex_db.json" "$WORK_DIR/state/"
cp "$PREFIX/opt/sistema_comercial/"*.sh "$WORK_DIR/scripts/" 2>/dev/null || true

git -C "$WORK_DIR" add .
git -C "$WORK_DIR" commit -m "vortex v4.1: kit completo e estado sincronizado" || echo "[INFO] Nada novo para commitar."
git -C "$WORK_DIR" push origin HEAD || echo "[AVISO] Configure credenciais/token Git no Termux para concluir o push."

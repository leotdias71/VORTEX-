#!/data/data/com.termux/files/usr/bin/bash
echo "=== [VORTEX v4.1: FINALIZACAO DE KIT E ENVIO AO GITHUB] ==="

# 1. Garante python-pip e venv sem quebrar o pacote do sistema
pkg install -y python-pip
python -m venv "$PREFIX/opt/sistema_comercial/venv_vortex" 2>/dev/null || true

# 2. Gera vortex_db.json
cat << 'JSONEOF' > "$PREFIX/opt/sistema_comercial/vortex_db.json"
{
  "sistema": "Vortex",
  "versao": "4.1",
  "orquestrador": "GEMINI",
  "ambiente_local": "TERMUX",
  "ambiente_remoto": "GOOGLE_COLAB",
  "caminho_persistencia": "$PREFIX/opt/sistema_comercial/",
  "repositorio": "https://github.com/leotdias71/VORTEX-.git"
}
JSONEOF

# 3. Gera vortex_colab_bridge.ipynb
cat << 'NBEOF' > "$PREFIX/opt/sistema_comercial/notebooks/vortex_colab_bridge.ipynb"
{
 "cells": [
  {
   "cell_type": "code",
   "execution_count": null,
   "metadata": {},
   "outputs": [],
   "source": [
    "import json, os, subprocess\n",
    "REPO_URL = \"https://github.com/leotdias71/VORTEX-.git\"\n",
    "DEST_DIR = \"/content/VORTEX-\"\n",
    "if not os.path.exists(DEST_DIR):\n",
    "    subprocess.run([\"git\", \"clone\", \"--depth\", \"1\", REPO_URL, DEST_DIR], check=False)\n",
    "else:\n",
    "    subprocess.run([\"git\", \"-C\", DEST_DIR, \"pull\", \"--ff-only\"], check=False)\n",
    "db_path = os.path.join(DEST_DIR, \"state\", \"vortex_db.json\")\n",
    "print(\"vortex_db.json no Colab:\", os.path.exists(db_path))"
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

# 4. Prepara repo_vortex, normaliza URL limpa e dispara push
WORK_DIR="$PREFIX/opt/sistema_comercial/repo_vortex"
REPO_URL="https://github.com/leotdias71/VORTEX-.git"

if [ ! -d "$WORK_DIR/.git" ]; then
    git clone "$REPO_URL" "$WORK_DIR"
else
    git -C "$WORK_DIR" remote set-url origin "$REPO_URL"
    git -C "$WORK_DIR" pull --ff-only || true
fi

mkdir -p "$WORK_DIR/notebooks" "$WORK_DIR/state" "$WORK_DIR/scripts"
cp "$PREFIX/opt/sistema_comercial/notebooks/vortex_colab_bridge.ipynb" "$WORK_DIR/notebooks/"
cp "$PREFIX/opt/sistema_comercial/vortex_db.json" "$WORK_DIR/state/"
cp "$PREFIX/opt/sistema_comercial/"*.sh "$WORK_DIR/scripts/" 2>/dev/null || true

git -C "$WORK_DIR" add .
git -C "$WORK_DIR" commit -m "vortex v4.1: sincroniza kit colab e estado json" || echo "[INFO] Sem novas alteracoes."
echo ">>> INFORME SEU USUARIO E SUA CREDENCIAL/TOKEN NO PROMPT DO GIT ABAIXO <<<"
git -C "$WORK_DIR" push -u origin HEAD

#!/data/data/com.termux/files/usr/bin/bash
echo "=== [VORTEX v4.1: CONSOLIDACAO LOCAL SEM DEPENDENCIA DE PUSH] ==="

cat << 'JSONEOF' > "$PREFIX/opt/sistema_comercial/vortex_db.json"
{
  "sistema": "Vortex",
  "versao": "4.1",
  "orquestrador": "GEMINI",
  "ambiente_local": "TERMUX",
  "ambiente_remoto": "GOOGLE_COLAB",
  "caminho_persistencia": "$PREFIX/opt/sistema_comercial/",
  "modo_operacao": "local_sem_push_pendente"
}
JSONEOF

cat << 'NBEOF' > "$PREFIX/opt/sistema_comercial/notebooks/vortex_colab_bridge.ipynb"
{
 "cells": [
  {
   "cell_type": "code",
   "execution_count": null,
   "metadata": {},
   "outputs": [],
   "source": [
    "import os\n",
    "with open('/proc/meminfo', 'r') as f:\n",
    "    for linha in f:\n",
    "        if linha.startswith(('MemTotal:', 'MemAvailable:','SwapFree:')):\n",
    "            print(linha.strip())\n",
    "print('Notebook vortex_colab_bridge.ipynb ativo no Google Colab.')"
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

ls -la "$PREFIX/opt/sistema_comercial/vortex_db.json" "$PREFIX/opt/sistema_comercial/notebooks/vortex_colab_bridge.ipynb"
echo "[OK] Arquivos locais prontos sem exigir senha ou push."

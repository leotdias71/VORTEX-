#!/data/data/com.termux/files/usr/bin/bash
echo "=== [VORTEX v4.1: DEPURACAO E OTIMIZACAO DE VELOCIDADE - TERMUX] ==="

# 1. Limpeza de caches temporarios e bytecode obsoleto
rm -rf "$PREFIX/tmp/*" ~/.cache/*
find "$PREFIX/opt/sistema_comercial" -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null
find "$PREFIX/opt/sistema_comercial" -type f -name "*.pyc" -delete 2>/dev/null

# 2. Auditoria de integridade dos arquivos centrais
echo "--- INTEGRIDADE DO DIRETORIO VORTEX ---"
ls -lh "$PREFIX/opt/sistema_comercial/vortex_db.json" "$PREFIX/opt/sistema_comercial/notebooks/vortex_colab_bridge.ipynb" 2>/dev/null || echo "[AVISO] Verifique arquivos base."

# 3. Leitura rapida de RAM e Swap
echo "--- ESTADO DE MEMORIA ---"
free -h

echo "=== [DEPURACAO CONCLUIDA] ==="

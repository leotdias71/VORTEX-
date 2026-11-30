#!/data/data/com.termux/files/usr/bin/bash
echo "=== [VORTEX v4.1: PROTOCOLO DE VELOCIDADE PRE-COLAB] ==="

# 1. Limpeza de temporarios e bytecode Python no Termux
rm -rf "$PREFIX/tmp/*" ~/.cache/*
find "$PREFIX/opt/sistema_comercial" -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null
find "$PREFIX/opt/sistema_comercial" -type f -name "*.pyc" -delete 2>/dev/null

# 2. Atualizacao de estado local em vortex_db.json
cat << 'JSONEOF' > "$PREFIX/opt/sistema_comercial/vortex_db.json"
{
  "sistema": "Vortex",
  "versao": "4.1",
  "orquestrador": "GEMINI",
  "ambiente_local": "TERMUX",
  "ambiente_remoto": "GOOGLE_COLAB",
  "caminho_persistencia": "$PREFIX/opt/sistema_comercial/",
  "protocolo_ativo": "offload_termux_pre_colab_clean"
}
JSONEOF

# 3. Verificacao de memoria livre antes de abrir o navegador
free -h
echo "[OK] Limpeza concluida. Abra apenas uma aba do Colab no navegador."

#!/data/data/com.termux/files/usr/bin/bash
echo "=== [APDVE / AEO: CORRECAO PIP TERMUX + SYNC VORTEX_DB.JSON] ==="

# 1. Garante python-pip via gerenciador nativo do Termux sem quebrar o sistema
pkg install -y python-pip

# 2. Cria ambiente virtual isolado para pacotes adicionais (ex.: jupyter)
python -m venv $PREFIX/opt/sistema_comercial/venv_vortex
$PREFIX/opt/sistema_comercial/venv_vortex/bin/pip install --no-input notebook ipykernel || echo "[INFO] venv criado; instale pacotes extras conforme necessidade."

# 3. Gera o estado sincronizado em $PREFIX/opt/sistema_comercial/vortex_db.json
cat << 'JSONEOF' > $PREFIX/opt/sistema_comercial/vortex_db.json
{
  "sistema": "Vortex",
  "versao": "4.1",
  "ambiente_ativo": "TERMUX",
  "orquestrador": "GEMINI",
  "caminho_persistencia": "$PREFIX/opt/sistema_comercial/",
  "repositorio_alvo": "https://github.com/leotdias71/VORTEX-.git",
  "notebook_bridge": "$PREFIX/opt/sistema_comercial/notebooks/vortex_colab_bridge.ipynb",
  "venv_path": "$PREFIX/opt/sistema_comercial/venv_vortex",
  "diagnostico_apdve": {
    "ultimo_bloqueio": "pip install --upgrade pip bloqueado pelo Termux (python-pip gerenciado via pkg)",
    "correcao_aplicada": "pkg install -y python-pip + isolamento em venv_vortex",
    "adb_daemon": "tcp:5037"
  }
}
JSONEOF

echo "[OK] Estado salvo em: $PREFIX/opt/sistema_comercial/vortex_db.json"

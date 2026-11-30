#!/data/data/com.termux/files/usr/bin/bash
echo "=== [AGENTE AEO: INICIANDO JUPYTER LOCAL VORTEX] ==="
cd $PREFIX/opt/sistema_comercial/notebooks
jupyter notebook --ip=127.0.0.1 --port=8888 --no-browser \
  --NotebookApp.allow_origin='https://colab.research.google.com' \
  --NotebookApp.port_retries=0 \
  --NotebookApp.token='vortex_local_token'

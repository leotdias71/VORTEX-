#!/data/data/com.termux/files/usr/bin/bash
echo "=== [VORTEX v4.1: PROVISIONAMENTO ADB + JUPYTER LOCAL] ==="

# 1. Instalacao de dependencias essenciais sem exigir root
pkg update -y && pkg install -y android-tools python git

# 2. Instalacao enxuta do Jupyter Notebook para runtime local leve
pip install --upgrade pip
pip install notebook ipykernel

# 3. Criacao do gerenciador de limpeza extrema de RAM e Chrome via ADB
cat << 'INNER' > $PREFIX/opt/sistema_comercial/chrome_purge.sh
#!/data/data/com.termux/files/usr/bin/bash
echo "=== [AGENTE AC/AOSTJ: PURGA DE CACHE E RAM ANDROID] ==="
adb shell pm trim-caches 1024M
adb shell am force-stop com.android.chrome
adb shell am kill-all
sync
echo "--- MEMORIA LIBERADA (STATUS ATUAL) ---"
free -h
INNER
chmod +x $PREFIX/opt/sistema_comercial/chrome_purge.sh

# 4. Criacao do inicializador de servidor Jupyter na porta 8888 (Loopback)
cat << 'JUP' > $PREFIX/opt/sistema_comercial/start_jupyter_vortex.sh
#!/data/data/com.termux/files/usr/bin/bash
echo "=== [AGENTE AEO: INICIANDO JUPYTER LOCAL VORTEX] ==="
cd $PREFIX/opt/sistema_comercial/notebooks
jupyter notebook --ip=127.0.0.1 --port=8888 --no-browser \
  --NotebookApp.allow_origin='https://colab.research.google.com' \
  --NotebookApp.port_retries=0 \
  --NotebookApp.token='vortex_local_token'
JUP
chmod +x $PREFIX/opt/sistema_comercial/start_jupyter_vortex.sh

echo "============================================================"
echo "PARA PAREAR O ADB AGORA (EM TELA DIVIDIDA), EXECUTE:"
echo "adb pair 127.0.0.1:PORTA_PAREAMENTO CODIGO_6_DIGITOS"
echo "adb connect 127.0.0.1:PORTA_CONEXAO"
echo "============================================================"
echo "COMANDOS DISPONIVEIS EM \$PREFIX/opt/sistema_comercial/:"
echo "1) bash \$PREFIX/opt/sistema_comercial/chrome_purge.sh"
echo "2) bash \$PREFIX/opt/sistema_comercial/start_jupyter_vortex.sh"

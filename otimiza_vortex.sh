#!/data/data/com.termux/files/usr/bin/bash
echo "=== [VORTEX: LIMPEZA DE CACHE E DEPURACAO TERMUX] ==="

# 1. Limpeza de cache de pacotes APT e logs temporarios do Termux
apt-get clean
rm -rf $PREFIX/tmp/*
rm -rf ~/.cache/*

# 2. Remocao recursiva de bytecode Python obsoleto no diretorio do sistema
find $PREFIX/opt/sistema_comercial -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null
find $PREFIX/opt/sistema_comercial -type f -name "*.pyc" -delete 2>/dev/null

# 3. Verificacao de memoria RAM disponivel no Android
echo "--- STATUS DE MEMORIA RAM ---"
free -h

# 4. Otimizacao via ADB Local (se pareado via Depuracao Wi-Fi)
if command -v adb >/dev/null 2>&1; then
    if adb devices | grep -q "device$"; then
        echo "--- LIMPANDO CACHE DO CHROME VIA ADB ---"
        adb shell pm trim-caches 512M
        adb shell am force-stop com.android.chrome
        echo "Cache aparado e processos do Chrome encerrados."
    else
        echo "[AVISO] ADB instalado, mas nenhum dispositivo pareado localmente."
    fi
else
    echo "[INFO] Para controle direto do Chrome sem root, instale: pkg install android-tools"
fi
echo "=== [EXECUCAO CONCLUIDA] ==="

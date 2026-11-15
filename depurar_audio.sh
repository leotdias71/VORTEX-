#!/data/data/com.termux/files/usr/bin/bash
GREEN='\033[0;32m'
CYAN='\033[0;36m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

echo -e "${CYAN}[🟢 VORTEX v4.1] Iniciando Depuração e Otimização do Servidor de Áudio...${NC}"

pkill -9 -f "pulseaudio" 2>/dev/null
pkill -9 -f "mpv" 2>/dev/null
pkill -9 -f "play" 2>/dev/null
pkill -9 -f "ffmpeg" 2>/dev/null

rm -rf ~/.config/pulse/* 2>/dev/null
rm -rf $PREFIX/tmp/pulse* 2>/dev/null
rm -rf $PREFIX/tmp/*.wav $PREFIX/tmp/*.mp3 $PREFIX/tmp/*.ogg 2>/dev/null

mkdir -p ~/.config/pulse/
cat << 'PULSE_CONF' > ~/.config/pulse/daemon.conf
default-sample-format = s16le
default-sample-rate = 48000
alternate-sample-rate = 44100
default-sample-channels = 2
default-fragment-size-msec = 25
default-fragments = 4
PULSE_CONF

pulseaudio --start --exit-idle-time=-1 2>/dev/null

PID_PULSE=$(pgrep -f "pulseaudio")
if [ -n "$PID_PULSE" ]; then
    echo -e "${GREEN}[🟢 VORTEX v4.1] Servidor de áudio depurado e ativo (PID: $PID_PULSE).${NC}"
else
    echo -e "${YELLOW}[!] PulseAudio não necessário ou operando via driver nativo OpenSL ES.${NC}"
fi

$PREFIX/opt/sistema_comercial/status_vortex.sh

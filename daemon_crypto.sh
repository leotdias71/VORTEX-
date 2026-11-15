#!/data/data/com.termux/files/usr/bin/bash
DIR_APP="$PREFIX/opt/sistema_comercial"
SCRIPT_PYTHON="$DIR_APP/app_crypto.py"
LOG_FILE="$DIR_APP/crypto_api.log"
PID_FILE="$DIR_APP/crypto_api.pid"

start_service() {
    if [ -f "$PID_FILE" ] && kill -0 $(cat "$PID_FILE") 2>/dev/null; then
        echo "[!] Serviço já ativo (PID: $(cat "$PID_FILE"))."
        return
    fi
    nohup python3 "$SCRIPT_PYTHON" > "$LOG_FILE" 2>&1 &
    echo $! > "$PID_FILE"
    echo "[+] Serviço iniciado (PID: $(cat "$PID_FILE"))."
}

stop_service() {
    if [ -f "$PID_FILE" ]; then
        kill $(cat "$PID_FILE") 2>/dev/null
        rm -f "$PID_FILE"
        echo "[+] Serviço parado."
    fi
}

status_service() {
    if [ -f "$PID_FILE" ] && kill -0 $(cat "$PID_FILE") 2>/dev/null; then
        echo "[=] Status: ATIVO (PID: $(cat "$PID_FILE"))"
    else
        echo "[=] Status: INATIVO"
    fi
}

case "$1" in
    start) start_service ;;
    stop) stop_service ;;
    restart) stop_service; sleep 1; start_service ;;
    status) status_service ;;
    *) echo "Uso: $0 {start|stop|restart|status}" ;;
esac

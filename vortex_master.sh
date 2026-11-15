#!/usr/bin/env bash
# ==============================================================================
# VORTEX MASTER PIPELINE v4.1 - Unidade Unificada de Alta Performance
# Caminho: $PREFIX/opt/sistema_comercial/vortex_master.sh
# ==============================================================================

VAULT_DIR="$PREFIX/opt/sistema_comercial"
LOG_MASTER="$VAULT_DIR/vortex_system.log"

log_sys() {
    echo "[$(date +'%Y-%m-%d %H:%M:%S')] [$1] $2" | tee -a "$LOG_MASTER"
}

# --- MÓDULO 1: COFRE CRIPTOGRÁFICO (AES-256 + SHRED) ---
fn_vault() {
    local action="$1"
    local target="$2"
    case "$action" in
        --encrypt|-e)
            if [ -f "$target" ]; then
                gpg --batch --yes --symmetric --cipher-algo AES256 -o "${target}.gpg" "$target" 2>/dev/null
                shred -u "$target"
                log_sys "VAULT" "Arquivo $target cifrado e sanitizado via shred."
            fi
            ;;
        --read|-r)
            if [ -f "${target}.gpg" ]; then
                gpg --decrypt --quiet "${target}.gpg"
            fi
            ;;
    esac
}

# --- MÓDULO 2: AUDITORIA LOCAL DE SOCKETS (HARDENING) ---
fn_audit_sockets() {
    log_sys "AUDIT" "Executando varredura rápida de sockets em escuta..."
    if command -v ss &>/dev/null; then
        ss -tuln | grep LISTEN
    elif command -v netstat &>/dev/null; then
        netstat -tuln | grep LISTEN
    fi
}

# --- MÓDULO 3: PIPELINE DE MÍDIA DE BAIXA LATÊNCIA ---
fn_process_audio() {
    log_sys "MEDIA" "Buscando mídia mais recente em ~/storage/downloads/..."
    local latest_audio
    latest_audio=$(ls -t ~/storage/downloads/*.{mp3,wav,m4a,ogg,flac,aac,opus,3gp} 2>/dev/null | head -n 1)
    
    if [ -n "$latest_audio" ]; then
        log_sys "MEDIA" "Processando: $latest_audio"
        play -n synth 0.2 sin 1000 2>/dev/null
        ffmpeg -y -i "$latest_audio" -ac 1 -ar 16000 -af "highpass=f=150, lowpass=f=3500" "$VAULT_DIR/audio_processado.wav" -loglevel error
        play -n synth 0.2 sin 1000 2>/dev/null
        log_sys "MEDIA" "Áudio otimizado salvo em $VAULT_DIR/audio_processado.wav"
    else
        log_sys "MEDIA" "Nenhum arquivo de áudio compatível localizado."
    fi
}

# --- MÓDULO 4: DAEMON BACKGROUND WATCHDOG ---
fn_start_watchdog() {
    log_sys "WATCHDOG" "Iniciando daemon de monitoramento assíncrono..."
    (
        while true; do
            for file in "$VAULT_DIR"/*.txt; do
                [ -e "$file" ] || continue
                fn_vault --encrypt "$file"
            done
            sleep 3
        done
    ) &
    log_sys "WATCHDOG" "Daemon ativo em segundo plano (PID: $!)."
}

# --- INTERFACE DE COMANDO UNIFICADA ---
case "$1" in
    --init|init)
        fn_start_watchdog
        fn_audit_sockets
        ;;
    --media|media)
        fn_process_audio
        ;;
    --vault|vault)
        fn_vault "$2" "$3"
        ;;
    --audit|audit)
        fn_audit_sockets
        ;;
    *)
        echo "Uso: vortex {init|media|vault|audit}"
        ;;
esac

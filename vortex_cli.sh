#!/data/data/com.termux/files/usr/bin/bash
VORTEX_DIR="$PREFIX/opt/sistema_comercial"

case "$1" in
    pulse)
        python3 "$VORTEX_DIR/vortex_neuromodulator_n5.py"
        ;;
    sleep)
        python3 "$VORTEX_DIR/vortex_daemon.py" --sleep
        ;;
    run)
        shift
        python3 "$VORTEX_DIR/vortex_daemon.py" "GEMINI_ROOT" "$*"
        ;;
    audit)
        python3 "$VORTEX_DIR/vortex_surface_auditor_n1.py" "$2"
        ;;
    export-colab)
        python3 "$VORTEX_DIR/vortex_colab_bridge.py"
        ;;
    import-colab)
        python3 "$VORTEX_DIR/vortex_colab_bridge.py" --import
        ;;
    sync)
        python3 "$VORTEX_DIR/vortex_neuromodulator_n5.py" > /dev/null
        cat "$VORTEX_DIR/vortex_db.json"
        ;;
    status)
        ls -lh "$VORTEX_DIR"
        ;;
    *)
        echo "VORTEX v4.2 CLI | Comandos: pulse | sleep | run <cmd> | audit <url> | export-colab | import-colab | sync | status"
        ;;
esac

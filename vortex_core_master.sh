#!/usr/bin/env bash
# Vortex Architecture v4.1 - Master Orchestrator
DIR="$PREFIX/opt/sistema_comercial"
echo "=================================================="
echo " 🟢 VORTEX v4.1 | MASTER OPERACIONAL"
echo "=================================================="
echo "[1] Agente AVP (Análise Lógica HTTP)"
echo "[2] Agente APM (Gestor de Privilégios)"
echo "[3] Agente ARS (Auditor de Serviços/Portas)"
echo "[4] Monitor de Integridade SHA256"
echo "=================================================="
read -p "Opção: " opt
case $opt in
    1) read -p "URL Alvo: " url; python3 $DIR/avp_analyzer.py "$url" ;;
    2) read -p "Comando APM: " cmd; python3 $DIR/apm_manager.py "$cmd" ;;
    3) read -p "Host: " h; read -p "Porta: " p; python3 $DIR/ars_auditor.py "$h" "$p" ;;
    4) python3 $DIR/file_integrity_monitor.py ;;
    *) echo "Opção inválida." ;;
esac

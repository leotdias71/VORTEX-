#!/bin/bash
# Monitor em tempo real de hardware no Termux

LOG_FILE="$PREFIX/opt/sistema_comercial/hardware_telemetry.log"
echo "TIMESTAMP | RAM USADA / TOTAL | TEMP CPU (°C)" > "$LOG_FILE"

echo "[*] Iniciando monitoramento contínuo (Ctrl+C para encerrar)..."

while true; do
    TIMESTAMP=$(date "+%Y-%m-%d %H:%M:%S")
    
    # Leitura de Memória
    RAM_INFO=$(free -m | awk 'NR==2{printf "%sMB / %sMB (%.2f%%)", $3, $2, $3*100/$2}')
    
    # Leitura de Temperatura da CPU
    TEMP="N/A"
    for tz in /sys/class/thermal/thermal_zone*/temp; do
        if [ -f "$tz" ]; then
            RAW_TEMP=$(cat "$tz" 2>/dev/null)
            if [ "$RAW_TEMP" -gt 1000 ]; then
                TEMP=$(awk "BEGIN {print $RAW_TEMP/1000}")
            else
                TEMP=$RAW_TEMP
            fi
            break
        fi
    done
    
    LOG_LINE="$TIMESTAMP | RAM: $RAM_INFO | CPU Temp: ${TEMP}°C"
    echo "$LOG_LINE"
    echo "$LOG_LINE" >> "$LOG_FILE"
    sleep 2
done

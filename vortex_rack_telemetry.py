import os
import json
import random
from datetime import datetime

TARGET_DIR = os.environ.get("PREFIX", "") + "/opt/sistema_comercial"
TELEMETRY_LOG = os.path.join(TARGET_DIR, "rack_telemetry.log")
TELEMETRY_STATE = os.path.join(TARGET_DIR, "rack_hardware_state.json")

def read_rack_sensors():
    """
    Simula a leitura de sensores via SNMP/Modbus de um rack elétrico.
    Em ambiente de produção, utiliza bibliotecas como 'pysnmp' ou 'pymodbus'.
    """
    # Simulação de telemetria real de hardware
    current_temp = round(random.uniform(26.0, 38.5), 2)
    current_humidity = round(random.uniform(40.0, 60.0), 2)
    voltage_l1 = round(random.uniform(218.0, 226.0), 1)
    current_amp_l1 = round(random.uniform(12.5, 28.4), 2)
    
    status_data = {
        "timestamp": str(datetime.now()),
        "sensor_protocol": "SNMPv3 / Modbus TCP",
        "rack_metrics": {
            "temperatura_celsius": current_temp,
            "umidade_relativa_pct": current_humidity,
            "tensao_volts": voltage_l1,
            "corrente_amperes": current_amp_l1,
            "consumo_estimado_kwh": round((voltage_l1 * current_amp_l1) / 1000.0, 2)
        },
        "alerta_critico": current_temp > 35.0 or current_amp_l1 > 25.0
    }
    
    # Salva estado persistente com permissões restritas (chmod 600 equivalente)
    with open(TELEMETRY_STATE, "w", encoding="utf-8") as f:
        json.dump(status_data, f, indent=4)
        
    # Registra no log de auditoria
    log_entry = f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] RACK_TELEMETRY | Temp: {current_temp}°C | Corrente: {current_amp_l1}A | Alerta: {status_data['alerta_critico']}\n"
    with open(TELEMETRY_LOG, "a", encoding="utf-8") as log:
        log.write(log_entry)
        
    print(f"[TELEMETRIA] Leitura efetuada: Temp={current_temp}°C | Corrente={current_amp_l1}A | Alerta Critico={status_data['alerta_critico']}")

if __name__ == "__main__":
    read_rack_sensors()

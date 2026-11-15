import os
import json
from datetime import datetime

STATE_FILE = "vortex_state.json"

def audit_system_state():
    print(f"[{datetime.now()}] [APDVE] Iniciando varredura de integridade do ecossistema Vortex...")
    
    # Verifica diretório oficial
    target_dir = os.environ.get("PREFIX", "") + "/opt/sistema_comercial"
    if not os.path.exists(target_dir):
        os.makedirs(target_dir, exist_ok=True)
        print(f"[ARA] Diretório recriado: {target_dir}")
        
    # Verifica arquivos críticos da CPU simulada
    required_files = ["delta_register_sim.py", "delta_alu_sim.py", "delta_riscv_decoder.py"]
    status = {}
    for file in required_files:
        path = os.path.join(target_dir, file)
        exists = os.path.exists(path)
        status[file] = "OK" if exists else "MISSING"
        print(f" -> Arquivo {file}: {status[file]}")
        
    # Salva estado de auditoria
    state_data = {
        "timestamp": str(datetime.now()),
        "status_files": status,
        "node_level": "Level 4 - Global Orchestration"
    }
    
    with open(os.path.join(target_dir, STATE_FILE), "w") as f:
        json.dump(state_data, f, indent=4)
    print(f"[SYNC] Estado local sincronizado em {STATE_FILE}")

if __name__ == "__main__":
    audit_system_state()

import os
import time
import json
from datetime import datetime

STATE_FILE = "vortex_state.json"
TARGET_DIR = os.environ.get("PREFIX", "") + "/opt/sistema_comercial"
REQUIRED_FILES = ["delta_register_sim.py", "delta_alu_sim.py", "delta_riscv_decoder.py", "vortex_watcher.py"]

def run_daemon():
    print(f"[{datetime.now()}] [VORTEX DAEMON] Iniciado em segundo plano no Termux (Nível 3/1)...")
    while True:
        try:
            os.makedirs(TARGET_DIR, exist_ok=True)
            status = {}
            for file in REQUIRED_FILES:
                path = os.path.join(TARGET_DIR, file)
                exists = os.path.exists(path)
                status[file] = "OK" if exists else "MISSING"
                
            state_data = {
                "timestamp": str(datetime.now()),
                "status_files": status,
                "node_level": "Level 3 - APDVE / Level 1 - ARA Active"
            }
            
            with open(os.path.join(TARGET_DIR, STATE_FILE), "w") as f:
                json.dump(state_data, f, indent=4)
                
        except Exception as e:
            print(f"[{datetime.now()}] [ERRO DAEMON]: {e}")
            
        # Intervalo de verificação de 30 segundos
        time.sleep(30)

if __name__ == "__main__":
    run_daemon()

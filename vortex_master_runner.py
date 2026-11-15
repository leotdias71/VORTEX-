import os
import subprocess
import json
from datetime import datetime

TARGET_DIR = os.environ.get("PREFIX", "") + "/opt/sistema_comercial"

def run_all_pending_modules():
    print(f"[{datetime.now()}] [VORTEX MASTER] Executando varredura e consolidação de todos os módulos pendentes...")
    
    modules = [
        "vortex_watcher.py",
        "vortex_sync_manager.py",
        "vortex_rack_telemetry.py",
        "vortex_ai_hunter_core.py"
    ]
    
    results = {}
    for mod in modules:
        path = os.path.join(TARGET_DIR, mod)
        if os.path.exists(path):
            print(f" -> Executando módulo: {mod}")
            res = subprocess.run(["python3", path], capture_output=True, text=True)
            results[mod] = "SUCCESS" if res.returncode == 0 else "ERROR"
        else:
            results[mod] = "MISSING"
            
    master_report = {
        "timestamp": str(datetime.now()),
        "execution_summary": results,
        "status": "ALL_PENDING_MODULES_SYNCED"
    }
    
    report_path = os.path.join(TARGET_DIR, "vortex_master_execution_report.json")
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(master_report, f, indent=4)
        
    print(f"[SYNC] Relatório mestre consolidado com sucesso em: {report_path}")

if __name__ == "__main__":
    run_all_pending_modules()

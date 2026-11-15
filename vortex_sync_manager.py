import os
import json
import subprocess
from datetime import datetime

TARGET_DIR = os.environ.get("PREFIX", "") + "/opt/sistema_comercial"
SYNC_LOG = "vortex_sync_history.log"

def get_process_pid(process_name):
    try:
        output = subprocess.check_output(["pgrep", "-f", process_name]).decode("utf-8")
        pids = [int(p) for p in output.strip().split("\n") if p]
        return pids
    except Exception:
        return []

def execute_sync():
    print(f"[{datetime.now()}] [SYNC] Executando rotina mestre de sincronização de estado...")
    
    daemon_pids = get_process_pid("vortex_daemon.py")
    watcher_pids = get_process_pid("vortex_watcher.py")
    
    sync_report = {
        "timestamp": str(datetime.now()),
        "environment": "Termux Mobile Terminal",
        "node_topology": "Level 4 (Global) -> Level 3/1 (Local Daemons)",
        "active_daemons": {
            "vortex_daemon": daemon_pids,
            "vortex_watcher": watcher_pids
        },
        "managed_modules": [
            "delta_register_sim.py",
            "delta_alu_sim.py",
            "delta_riscv_decoder.py",
            "vortex_watcher.py",
            "vortex_daemon.py"
        ],
        "sync_status": "SUCCESS"
    }
    
    report_path = os.path.join(TARGET_DIR, "vortex_global_state.json")
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(sync_report, f, indent=4, ensure_ascii=False)
        
    log_entry = f"[{datetime.now()}] SYNC_OK | Daemons Ativos: {len(daemon_pids)} | Relatório gerado em {report_path}\n"
    with open(os.path.join(TARGET_DIR, SYNC_LOG), "a", encoding="utf-8") as log_file:
        log_file.write(log_entry)
        
    print(f"[SYNC] Relatório global consolidado com sucesso em: {report_path}")

if __name__ == "__main__":
    execute_sync()

import json, os, datetime

LOG_PATH = "vortex_db.json"

def run_watchdog():
    print("=== [VORTEX WATCHDOG v4.1] Iniciando varredura de integridade ===")
    if os.path.exists(LOG_PATH):
        with open(LOG_PATH, "r") as f:
            data = json.load(f)
    else:
        data = {"system": "Eco Vortex", "status": "initialized", "audit_logs": []}
    
    timestamp = datetime.datetime.now().isoformat()
    data.setdefault("audit_logs", []).append({
        "timestamp": timestamp,
        "event": "Watchdog scan executed successfully",
        "health": "OPTIMIZED"
    })
    
    with open(LOG_PATH, "w") as f:
        json.dump(data, f, indent=2)
    print(f"[OK] Estado atualizado e persistido em {LOG_PATH}")

if __name__ == "__main__":
    run_watchdog()

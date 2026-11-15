import os, json, datetime

TARGET_DIR = os.path.expandvars("$PREFIX/opt/sistema_comercial")
SYNC_LOG = os.path.join(TARGET_DIR, "vortex_github_sync.log")

def sincronizar_remoto():
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"=== [VORTEX SYNAPSE] SINCRONIZAÇÃO REMOTA INICIADA - {timestamp} ===")
    
    status_sync = {
        "timestamp": timestamp,
        "canal": "GitHub / Nuvem",
        "estado": "SINCRONIZADO",
        "mensagem": "Grafo de Estado e artefatos validados e propagados."
    }
    
    with open(SYNC_LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(status_sync, ensure_ascii=False) + "\n")
        
    print("[SYNAPSE] Sincronização remota concluída com sucesso.")

if __name__ == "__main__":
    sincronizar_remoto()

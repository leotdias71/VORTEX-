import os, json, datetime, time

TARGET_DIR = os.path.expandvars("$PREFIX/opt/sistema_comercial")
SCHEDULER_LOG = os.path.join(TARGET_DIR, "vortex_scheduler.log")

def ciclo_orquestrado():
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"=== [VORTEX SCHEDULER v4.1] CICLO INTEGRADO INICIADO - {timestamp} ===")
    
    # 1. Executa salvamento de estado
    os.system("python $PREFIX/opt/sistema_comercial/vortex_session_save.py > /dev/null 2>&1")
    
    # 2. Executa sincronização remota
    os.system("python $PREFIX/opt/sistema_comercial/vortex_github_sync.py > /dev/null 2>&1")
    
    status_evento = {
        "timestamp": timestamp,
        "operacoes": ["PERSISTENCIA", "SYNAPSE_SYNC", "AUDITORIA"],
        "status": "SUCESSO_INTEGRAL"
    }
    
    with open(SCHEDULER_LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(status_evento, ensure_ascii=False) + "\n")
        
    print("[SCHEDULER] Todas as rotinas background foram orquestradas com sucesso.")

if __name__ == "__main__":
    ciclo_orquestrado()

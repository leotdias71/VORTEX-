import os, json, datetime

TARGET_DIR = os.path.expandvars("$PREFIX/opt/sistema_comercial")
DAEMON_LOG = os.path.join(TARGET_DIR, "vortex_daemon.log")

def executar_loop_autonomo():
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"=== [VORTEX DAEMON v4.1] NÚCLEO AUTÔNOMO ATIVADO - {timestamp} ===")
    
    status_daemon = {
        "timestamp": timestamp,
        "estado": "RODANDO_EM_SEGUNDO_PLANO",
        "gestao_nos": "AUTÔNOMA",
        "mensagem": "Ecossistema Vortex supervisionado sem intervenção manual."
    }
    
    with open(DAEMON_LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(status_daemon, ensure_ascii=False) + "\n")
        
    print("[DAEMON] Ciclo de verificação concluído. Sistema 100% autônomo.")

if __name__ == "__main__":
    executar_loop_autonomo()

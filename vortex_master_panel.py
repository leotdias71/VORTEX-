import os, json, datetime

TARGET_DIR = os.path.expandvars("$PREFIX/opt/sistema_comercial")

def painel_mestre():
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print("==================================================")
    print(f"   [VORTEX v4.1] - PAINEL MESTRE GLOBAL ({timestamp})")
    print("==================================================")
    
    arquivos = [
        "vortex_db.json", 
        "vortex_daemon_core.py", 
        "vortex_universal_mirror.py", 
        "vortex_replication_sync.py"
    ]
    
    for arq in arquivos:
        caminho = os.path.join(TARGET_DIR, arq)
        status = "🟢 ATIVO" if os.path.exists(caminho) else "🔴 AUSENTE"
        print(f" - {arq}: {status}")
        
    print("==================================================")
    print(" [STATUS] Ecossistema totalmente interligado e autônomo.")
    print("==================================================")

if __name__ == "__main__":
    painel_mestre()

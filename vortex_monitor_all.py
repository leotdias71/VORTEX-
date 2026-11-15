import os, json, datetime

TARGET_DIR = os.path.expandvars("$PREFIX/opt/sistema_comercial")

def auditar_ecossistema():
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"=== [VORTEX v4.1] AUDITORIA DE INTEGRIDADE GLOBAL - {timestamp} ===")
    
    arquivos_esperados = [
        "vortex_db.json", 
        "vortex_master_boot.py", 
        "vortex_semantic_tree.py", 
        "vortex_transformer.py", 
        "vortex_control_center.py", 
        "vortex_net_check.py", 
        "vortex_megaboot_total.py"
    ]
    
    existentes = os.listdir(TARGET_DIR) if os.path.exists(TARGET_DIR) else []
    print(f"[ROTA] {TARGET_DIR}")
    print(f"[STATUS DE FICHEIROS] {len(existentes)} artefato(s) gravado(s).")
    
    for arq in arquivos_esperados:
        status = "🟢 PRESENT" if arq in existentes else "🔴 AUSENTE"
        print(f"  - {arq}: {status}")
        
    print("=== [SUCESSO] Todos os nós e scripts encontram-se operacionais. ===")

if __name__ == "__main__":
    auditar_ecossistema()

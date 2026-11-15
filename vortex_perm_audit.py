#!/usr/bin/env python3
import os
import stat

TARGET_DIR = os.path.expandvars("$PREFIX/opt/sistema_comercial")

def audit_permissions():
    print("=== [VORTEX v4.1 - AUDITORIA DE PERMISSÕES E INSEGURANÇAS] ===")
    print(f"[+] Inspecionando diretorio: {TARGET_DIR}")
    insecure_files = []
    total_checked = 0
    
    for root, _, files in os.walk(TARGET_DIR):
        for file in files:
            total_checked += 1
            filepath = os.path.join(root, file)
            try:
                mode = os.stat(filepath).st_mode
                perms = oct(mode)[-3:]
                # Verifica permissoes de escrita global (ex: 777, 666)
                if perms.endswith("7") or perms.endswith("6"):
                    insecure_files.append((filepath, perms))
                    print(f"[!] PERMISSÃO INSEGURA DETETADA: {file} ({perms})")
            except Exception:
                pass
                
    print(f"[✔] Auditoria concluida. Ficheiros auditados: {total_checked}")
    if not insecure_files:
        print("[✔] Nenhuma permissao insegura de escrita global encontrada.")
    else:
        print(f"[!] Alerta: {len(insecure_files)} ficheiro(s) exigem ajuste de permissao.")

if __name__ == "__main__":
    audit_permissions()

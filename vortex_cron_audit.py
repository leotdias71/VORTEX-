#!/usr/bin/env python3
# Path: $PREFIX/opt/sistema_comercial/vortex_cron_audit.py

import os
import subprocess

def audit_cron_tasks():
    print("=== [VORTEX v4.1 - AUDITORIA DE AGENDAMENTOS E TAREFAS CRON] ===")
    
    # 1. Verificacao de crontab do utilizador atual
    print("[+] A verificar crontab do utilizador...")
    try:
        cron_output = subprocess.check_output("crontab -l 2>/dev/null || echo 'Sem tarefas crontab ativas.'", shell=True, text=True)
        print(cron_output.strip())
    except Exception as e:
        print(f"[!] Erro ao ler crontab: {e}")
        
    # 2. Verificacao de diretorios cron do sistema/Termux
    cron_dirs = [
        os.path.expandvars("$PREFIX/etc/cron.d"),
        os.path.expandvars("$PREFIX/etc/cron.daily"),
        os.path.expandvars("$PREFIX/var/spool/cron/crontabs")
    ]
    
    found_jobs = False
    for cdir in cron_dirs:
        if os.path.exists(cdir) and os.listdir(cdir):
            print(f"[!] Ficheiro(s) de agendamento detetados em: {cdir}")
            found_jobs = True
            
    if not found_jobs:
        print("[✔] Nenhum agendamento oculto detetado nos diretorios de sistema.")
        
    print("[✔] Auditoria de tarefas concluida com sucesso.")

if __name__ == "__main__":
    audit_cron_tasks()

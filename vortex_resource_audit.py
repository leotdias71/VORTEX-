#!/usr/bin/env python3
# Path: $PREFIX/opt/sistema_comercial/vortex_resource_audit.py

import os
import shutil

def audit_resources():
    print("=== [VORTEX v4.1 - AUDITORIA DE RECURSOS DE HARDWARE] ===")
    
    # 1. Verificacao de Espaco em Disco
    total, used, free = shutil.disk_usage(os.path.expandvars("$PREFIX"))
    gb = 1024 * 1024 * 1024
    print(f"[+] Disco Total: {total / gb:.2f} GB | Usado: {used / gb:.2f} GB | Livre: {free / gb:.2f} GB")
    
    # 2. Verificacao de Memoria RAM via /proc/meminfo
    try:
        with open("/proc/meminfo", "r") as f:
            lines = f.readlines()
            mem_total = 0
            mem_available = 0
            for line in lines:
                if "MemTotal" in line:
                    mem_total = int(line.split()[1]) // 1024
                elif "MemAvailable" in line:
                    mem_available = int(line.split()[1]) // 1024
            
            if mem_total > 0:
                mem_used = mem_total - mem_available
                print(f"[+] RAM Total: {mem_total} MB | Usada: {mem_used} MB | Livre/Disponível: {mem_available} MB")
            else:
                print("[!] Nao foi possivel ler os dados completos de RAM.")
    except Exception as e:
        print(f"[!] Erro ao ler /proc/meminfo: {e}")
        
    print("[✔] Auditoria de recursos concluida com sucesso.")

if __name__ == "__main__":
    audit_resources()

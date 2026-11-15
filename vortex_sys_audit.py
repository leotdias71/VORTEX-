#!/usr/bin/env python3
import shutil
import sys
import os

ESSENTIAL_TOOLS = ["clang", "python3", "git", "zstd", "bash", "curl"]

def audit_system():
    print("=== [VORTEX v4.1 - AUDITORIA DE BINÁRIOS E SUBSISTEMA] ===")
    print(f"[+] Versao do Python: {sys.version.split()[0]}")
    missing_tools = []
    for tool in ESSENTIAL_TOOLS:
        path = shutil.which(tool)
        if path:
            print(f"[✔] Ferramenta '{tool}': {path}")
        else:
            print(f"[!] ERRO: Ferramenta '{tool}' nao encontrada no PATH!")
            missing_tools.append(tool)
    if not missing_tools:
        print("[✔] Todos os binarios essenciais do sistema estao operacionais.")
    else:
        print(f"[!] Alerta: Ferramentas ausentes: {missing_tools}")

if __name__ == "__main__":
    audit_system()

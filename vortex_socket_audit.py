#!/usr/bin/env python3
# Path: $PREFIX/opt/sistema_comercial/vortex_socket_audit.py

import socket
import subprocess

def audit_sockets():
    print("=== [VORTEX v4.1 - AUDITORIA DE SOCKETS E CONEXÕES ATIVAS] ===")
    
    # 1. Testar escuta da Ponte Local (Porta 8888)
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(1.0)
        bridge_status = s.connect_ex(("127.0.0.1", 8888))
        if bridge_status == 0:
            print("[✔] Daemon de Ponte (Porta 8888): ATIVO E ESCUTANDO")
        else:
            print("[!] Daemon de Ponte (Porta 8888): INDISPONÍVEL / FECHADO")
            
    # 2. Rastrear conexoes/processos via ss ou netstat
    print("[+] A listar sockets e portas ativas no subsistema...")
    try:
        cmd = "ss -tuln 2>/dev/null || netstat -tuln 2>/dev/null || echo 'Ferramenta de rede nao encontrada.'"
        output = subprocess.check_output(cmd, shell=True, text=True)
        print(output.strip())
    except Exception as e:
        print(f"[!] Erro ao capturar sockets do sistema: {e}")

if __name__ == "__main__":
    audit_sockets()

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Vortex Architecture v4.1 - Agente ARS (Auditor de Resiliência de Serviços)
Caminho Oficial: $PREFIX/opt/sistema_comercial/ars_auditor.py
"""

import socket
import sys

def audit_service(host, port):
    print(f"[*] Auditando conectividade e resiliência em {host}:{port}...")
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(3)
        result = s.connect_ex((host, int(port)))
        if result == 0:
            print(f"[✓] Porta {port} no host {host} está ABERTA (Serviço Responsivo).")
        else:
            print(f"[!] Porta {port} no host {host} está FECHADA ou BLOQUEADA.")
        s.close()
    except Exception as e:
        print(f"[ERRO] Falha ao testar serviço: {e}")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Uso: python ars_auditor.py <HOST> <PORTA>")
    else:
        audit_service(sys.argv[1], sys.argv[2])

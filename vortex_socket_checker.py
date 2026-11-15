#!/usr/bin/env python3
# Path: $PREFIX/opt/sistema_comercial/vortex_socket_checker.py

import socket

# Portas de servicos comuns para verificacao de loopback
COMMON_PORTS = [21, 22, 80, 443, 3306, 5432, 8080, 8888]

def check_local_ports():
    print("=== [VORTEX v4.1 - INSPECÇÃO DE PORTAS LOCAIS DE LOOPBACK] ===")
    for port in COMMON_PORTS:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(0.2)
            result = s.connect_ex(('127.0.0.1', port))
            if result == 0:
                print(f"[!] PORTA ATIVA ENCONTRADA: {port}")
            else:
                print(f"[-] Porta {port}: Inativa/Fechada")

if __name__ == "__main__":
    check_local_ports()

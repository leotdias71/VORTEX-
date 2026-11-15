import os
import socket
import sys

def banner():
    print("==================================================")
    print(" 🟢 SISTEMA VORTEX 4.1 - MODULO DE PENTEST ETICO")
    print(" 🔵 AMBIENTE: TERMUX | 🟠 ESTADO: ATIVO E BLINDADO")
    print("==================================================")

def scan_target(target_ip, ports):
    banner()
    print(f"[*] Iniciando varredura de portas em: {target_ip}")
    for port in ports:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(0.5)
        result = s.connect_ex((target_ip, port))
        if result == 0:
            print(f"[+] Porta Aberta: {port}")
        s.close()

if __name__ == "__main__":
    target = "127.0.0.1"
    default_ports = [21, 22, 80, 443, 8080, 3306]
    scan_target(target, default_ports)

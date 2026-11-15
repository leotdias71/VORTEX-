#!/usr/bin/env python3
import socket
import json
from concurrent.futures import ThreadPoolExecutor

TARGET = "127.0.0.1"
PORTS = [21, 22, 80, 443, 3306, 5432, 8080, 8888, 9050]

def scan_port(port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.5)
        result = s.connect_ex((TARGET, port))
        return port, result == 0

def run_scanner():
    print("=== [VORTEX v4.1 - VARREDURA DE VULNERABILIDADES DE REDE] ===")
    print(f"[+] Alvo da auditoria: {TARGET}")
    open_ports = []
    with ThreadPoolExecutor(max_workers=10) as executor:
        results = executor.map(scan_port, PORTS)
        for port, is_open in results:
            if is_open:
                open_ports.append(port)
                print(f"[!] PORTA ABERTA DETETADA: {port}")
            else:
                print(f"[-] Porta {port}: Fechada")
    print(f"[✔] Varredura concluida. Portas abertas ativas: {open_ports}")

if __name__ == "__main__":
    run_scanner()

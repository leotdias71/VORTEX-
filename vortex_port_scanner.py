import socket
import os
import json
from datetime import datetime

TARGET_DIR = os.environ.get("PREFIX", "") + "/opt/sistema_comercial"
SCAN_LOG = os.path.join(TARGET_DIR, "vortex_scan.log")

def scan_target(host="127.0.0.1", ports=[21, 22, 80, 443, 4444, 8080]):
    print(f"[{datetime.now()}] [VORTEX HUNTER] Iniciando varredura nativa em {host}...")
    open_ports = []
    
    for port in ports:
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(1.0)
            result = s.connect_ex((host, port))
            if result == 0:
                open_ports.append(port)
                print(f" [+] Porta Aberta: {port}")
            s.close()
        except Exception as e:
            print(f" [!] Erro na porta {port}: {e}")
            
    scan_report = {
        "timestamp": str(datetime.now()),
        "target": host,
        "open_ports": open_ports,
        "status": "SCAN_COMPLETE"
    }
    
    with open(os.path.join(TARGET_DIR, "last_scan_result.json"), "w", encoding="utf-8") as f:
        json.dump(scan_report, f, indent=4)
        
    print(f"[SYNC] Relatório de varredura gravado com sucesso.")

if __name__ == "__main__":
    scan_target()

import socket
import json
import os
import sys

base_path = os.path.expandenv("$PREFIX/opt/sistema_comercial")
os.makedirs(base_path, exist_ok=True)

def scan_target(target_host, ports):
    """
    Realiza varredura nativa de portas via sockets TCP sem ferramentas externas.
    """
    scan_results = {"host": target_host, "open_ports": [], "closed_ports": []}
    
    print(f"[VORTEX RECON] Iniciando varredura nativa em: {target_host}")
    
    for port in ports:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1.0)
        result = sock.connect_ex((target_host, port))
        if result == 0:
            scan_results["open_ports"].append(port)
            print(f" -> Porta {port}: ABERTA")
        else:
            scan_results["closed_ports"].append(port)
        sock.close()
        
    return scan_results

if __name__ == "__main__":
    # Alvo padrão: Loopback local para validação de serviços internos
    target = "127.0.0.1"
    common_ports = [21, 22, 80, 443, 8080, 8888]
    
    results = scan_target(target, common_ports)
    
    output_file = os.path.join(base_path, "recon_results.json")
    with open(output_file, "w") as f:
        json.dump(results, f, indent=4)
        
    print(f"[VORTEX RECON] Resultados salvos em: {output_file}")

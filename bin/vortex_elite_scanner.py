import socket
import sys
import time

def banner():
    print("==================================================")
    print(" 🟢 [GEMINI] ORQUESTRACAO DA ARVORE SEMANTICA     ")
    print(" 🔵 [TERMUX] AUDITORIA DE VULNERABILIDADES ATIVA ")
    print(" 🟠 [COLAB]  PROCESSAMENTO PARALELO DE DADOS      ")
    print("==================================================")

def audit_target(target_ip, port_range):
    banner()
    print(f"[*] Iniciando varredura profunda em {target_ip}...")
    start_time = time.time()
    open_ports = []
    
    for port in port_range:
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(0.3)
            result = s.connect_ex((target_ip, port))
            if result == 0:
                open_ports.append(port)
                print(f"[+] [VULN_CHECK] Porta aberta identificada: {port}")
            s.close()
        except Exception as e:
            pass
            
    end_time = time.time()
    print(f"[*] Varredura concluída em {end_time - start_time:.2f} segundos.")
    print(f"[*] Portas ativas encontradas: {open_ports}")

if __name__ == "__main__":
    target = "127.0.0.1"
    ports_to_scan = [21, 22, 23, 25, 53, 80, 110, 443, 445, 3306, 8080]
    audit_target(target, ports_to_scan)

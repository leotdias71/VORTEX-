import socket, json, os

def audit_sockets():
    print("=== [VORTEX OSINT CORE] Executando varredura de portas e sockets locais ===")
    ports_to_check = [80, 443, 8080, 5000, 3000]
    results = {}
    for port in ports_to_check:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(0.5)
        res = s.connect_ex(('127.0.0.1', port))
        results[port] = "OPEN" if res == 0 else "CLOSED"
        s.close()
    
    print(f"Resultados da auditoria de sockets: {results}")
    
    db_path = "vortex_db.json"
    if os.path.exists(db_path):
        data = json.load(open(db_path))
    else:
        data = {}
    
    data["osint_audit"] = results
    json.dump(data, open(db_path, "w"), indent=2)
    print("[OK] Módulo OSINT compilado e integrado ao vortex_db.json")

if __name__ == "__main__":
    audit_sockets()

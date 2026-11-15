import socket
import json
import sys
from concurrent.futures import ThreadPoolExecutor

DIR_PERSISTENCIA = "$PREFIX/opt/sistema_comercial/relatorio_scan.json"

def verificar_porta(ip, porta):
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(0.5)
    resultado = sock.connect_ex((ip, porta))
    sock.close()
    if resultado == 0:
        return porta
    return None

def executar_varredura(alvo, porta_inicio=1, porta_fim=1024):
    try:
        ip = socket.gethostbyname(alvo)
    except socket.gaierror:
        print(f"[-] Falha na resolução DNS para: {alvo}")
        return

    print(f"[+] Iniciando varredura multithread em {alvo} ({ip}) [Portas {porta_inicio}-{porta_fim}]...")
    portas_abertas = []

    with ThreadPoolExecutor(max_workers=50) as executor:
        futures = [executor.submit(verificar_porta, ip, p) for p in range(porta_inicio, porta_fim + 1)]
        for future in futures:
            res = future.result()
            if res:
                portas_abertas.append(res)
                print(f"  [ABERTA] Porta {res}/TCP")

    relatorio = {
        "alvo": alvo,
        "ip": ip,
        "portas_abertas": portas_abertas,
        "total_abertas": len(portas_abertas)
    }

    with open("/data/data/com.termux/files/usr/opt/sistema_comercial/relatorio_scan.json", "w") as f:
        json.dump(relatorio, f, indent=4)

    print(f"[+] Varredura concluída. Relatório salvo em: $PREFIX/opt/sistema_comercial/relatorio_scan.json")

if __name__ == "__main__":
    alvo_input = sys.argv[1] if len(sys.argv) > 1 else "127.0.0.1"
    executar_varredura(alvo_input)

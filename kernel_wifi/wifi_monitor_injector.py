import os
import subprocess
import sys

def verify_wireless_interfaces():
    print("[*] Verificando interfaces wireless ativas...")
    result = subprocess.run(["iw", "dev"], capture_output=True, text=True)
    if result.returncode != 0:
        print("[-] Erro ao executar 'iw dev'. Verifique as permissões de root.")
        return False
    print(result.stdout)
    return True

if __name__ == "__main__":
    if verify_wireless_interfaces():
        print("[+] Subsistema pronto para injeção de quadros via APDVE.")
    else:
        sys.exit(1)

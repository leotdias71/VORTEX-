#!/data/data/com.termux/files/usr/bin/python3
import os
import socket
import stat
import subprocess
from iara_cli_bridge import sync_state

BASE_DIR = os.path.expandvars("$PREFIX/opt/sistema_comercial")
ENV_PATH = os.path.join(BASE_DIR, ".env_gemini")

def check_port(port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.3)
        return "ABERTA" if s.connect_ex(("127.0.0.1", port)) == 0 else "FECHADA"

def check_env_permissions():
    if not os.path.exists(ENV_PATH):
        return "AUSENTE"
    mode = oct(stat.S_IMODE(os.stat(ENV_PATH).st_mode))
    return f"OK ({mode})" if mode == "0o600" else f"ALERTA ({mode})"

def get_active_processes():
    try:
        out = subprocess.check_output(["ps", "-eo", "comm"], text=True)
        procs = [p.strip() for p in out.splitlines()[1:] if p.strip()]
        return sorted(list(set(procs)))
    except Exception as e:
        return [f"erro_ps: {str(e)}"]

def run_audit():
    relatorio = {
        "protocolo": "P04_Auditoria_Defensiva_Local",
        "portas_vortex": {
            "5000_flask_dashboard": check_port(5000),
            "8080_cli_webserver": check_port(8080)
        },
        "integridade_aostj_env": check_env_permissions(),
        "processos_ativos": get_active_processes(),
        "arquivos_diretorio": sorted(os.listdir(BASE_DIR))
    }
    sync_state("P04_AUDIT_REPORT", relatorio)
    print("=== [RELATORIO P04 CONCLUIDO] ===")
    print(f"Porta 5000 (Flask): {relatorio['portas_vortex']['5000_flask_dashboard']}")
    print(f"Porta 8080 (Web):   {relatorio['portas_vortex']['8080_cli_webserver']}")
    print(f"Seguranca .env:     {relatorio['integridade_aostj_env']}")
    print(f"Processos ativos:   {', '.join(relatorio['processos_ativos'])}")

if __name__ == "__main__":
    run_audit()

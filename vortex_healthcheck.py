import os
import json
import socket
import stat
from datetime import datetime, timezone

BASE_DIR = os.path.expandvars("$PREFIX/opt/sistema_comercial")
DB_PATH = os.path.join(BASE_DIR, "vortex_db.json")

DEFAULT_SCHEMA = {
    "sistema": "Vortex",
    "versao": "4.1",
    "arquitetura_multiagente": "IARA",
    "ambiente_execucao": "TERMUX",
    "repositorio": "leotdias71/VORTEX-",
    "ultima_auditoria_utc": None,
    "status_geral": "INICIALIZADO",
    "ocorrencias_criticas": [],
    "modulos": {
        "AC": "ATIVO",
        "APDVE": "ATIVO",
        "AOSTJ": "ATIVO",
        "ARA": "ATIVO"
    }
}

def verificar_porta_local(host="127.0.0.1", porta=5000):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.5)
        resultado = s.connect_ex((host, porta))
        return "ATIVA_LOCALHOST" if resultado == 0 else "INATIVA_DISPONIVEL"

def gravar_atomico(caminho, dados):
    tmp_path = f"{caminho}.tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(dados, f, indent=2, ensure_ascii=False)
    os.replace(tmp_path, caminho)
    os.chmod(caminho, stat.S_IRUSR | stat.S_IWUSR)

def executar_auditoria():
    ocorrencias = []
    os.makedirs(BASE_DIR, mode=0o700, exist_ok=True)

    if not os.path.exists(DB_PATH):
        estado = DEFAULT_SCHEMA.copy()
        ocorrencias.append("INFO: vortex_db.json ausente; esquema v4.1 criado automaticamente.")
    else:
        try:
            with open(DB_PATH, "r", encoding="utf-8") as f:
                estado = json.load(f)
            if not isinstance(estado, dict):
                raise ValueError("Estrutura raiz invalida.")
        except Exception as erro:
            backup_path = f"{DB_PATH}.corrompido.{int(datetime.now(timezone.utc).timestamp())}"
            os.replace(DB_PATH, backup_path)
            estado = DEFAULT_SCHEMA.copy()
            ocorrencias.append(f"CRITICO_CORRIGIDO: JSON corrompido movido para {os.path.basename(backup_path)} ({erro}).")

    status_porta = verificar_porta_local("127.0.0.1", 5000)
    estado["ultima_auditoria_utc"] = datetime.now(timezone.utc).isoformat()
    estado["porta_5000"] = status_porta
    estado["ocorrencias_criticas"] = [o for o in ocorrencias if "CRITICO" in o]
    estado["status_geral"] = "CONFORME" if not estado["ocorrencias_criticas"] else "RECUPERADO_COM_ALERTAS"

    gravar_atomico(DB_PATH, estado)

    relatorio = {
        "agente": "APDVE_AC_AOSTJ",
        "diretorio": BASE_DIR,
        "db_valido": True,
        "porta_5000": status_porta,
        "status_geral": estado["status_geral"],
        "eventos": ocorrencias
    }
    print(json.dumps(relatorio, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    executar_auditoria()

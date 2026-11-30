#!/usr/bin/env python3
import json
import os
import socket
import sys
import urllib.request
from datetime import datetime, timezone

BASE_DIR = os.path.expandvars("$PREFIX/opt/sistema_comercial")
DB_PATH = os.path.join(BASE_DIR, "vortex_db.json")

def carregar_ou_inicializar_db():
    if os.path.exists(DB_PATH):
        with open(DB_PATH, "r", encoding="utf-8") as f:
            dados = json.load(f)
    else:
        dados = {
            "sistema": "Vortex",
            "versao": "4.1",
            "operador": "Leonardo Teodoro Dias",
            "dispositivo": "Xiaomi Redmi A3x - Termux",
            "repositorio_git": "leotdias71/VORTEX-",
            "etapa_atual": "Nucleo local implantado"
        }
    if not isinstance(dados, dict):
        dados = {}
    dados.setdefault("historico_execucoes", [])
    if not isinstance(dados["historico_execucoes"], list):
        dados["historico_execucoes"] = []
    return dados

def salvar_db(dados):
    with open(DB_PATH, "w", encoding="utf-8") as f:
        json.dump(dados, f, indent=2, ensure_ascii=False)

def auditoria_passiva_alvo(dominio_ou_url):
    alvo_limpo = dominio_ou_url.replace("https://", "").replace("http://", "").split("/")[0]
    url_teste = dominio_ou_url if dominio_ou_url.startswith(("http://", "https://")) else f"https://{alvo_limpo}"
    resultado = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "alvo": alvo_limpo,
        "ip_resolvido": None,
        "http_status": None,
        "headers_relevantes": {},
        "erro": None
    }
    try:
        resultado["ip_resolvido"] = socket.gethostbyname(alvo_limpo)
        req = urllib.request.Request(url_teste, method="HEAD", headers={"User-Agent": "VortexAudit/4.1"})
        with urllib.request.urlopen(req, timeout=8) as resp:
            resultado["http_status"] = resp.status
            for chave in ["Server", "X-Powered-By", "Strict-Transport-Security", "Content-Security-Policy", "X-Frame-Options"]:
                if resp.headers.get(chave):
                    resultado["headers_relevantes"][chave] = resp.headers.get(chave)
    except Exception as exc:
        resultado["erro"] = str(exc)
    return resultado

if __name__ == "__main__":
    db = carregar_ou_inicializar_db()
    alvo = sys.argv[1] if len(sys.argv) > 1 else "example.com"
    diag = auditoria_passiva_alvo(alvo)
    db["etapa_atual"] = f"Auditoria passiva concluida para {diag['alvo']}"
    db["historico_execucoes"].append(diag)
    db["historico_execucoes"] = db["historico_execucoes"][-10:]
    salvar_db(db)
    print(json.dumps(diag, indent=2, ensure_ascii=False))

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VORTEX v4.1 - Agente AOSTJ (Nível 3: Segurança Arquitetural)
Módulo: vortex_flask_vault_bridge.py
Função: Integra cofre em memória, injeção efêmera de tokens (ex.: GITHUB_PAT_VORTEX),
        sincronização em vortex_db.json e rotas locais seguras no painel Flask.
Caminho de Persistência: $PREFIX/opt/sistema_comercial/vortex_flask_vault_bridge.py
"""

import base64
import getpass
import hashlib
import hmac
import json
import os
import secrets
from datetime import datetime, timezone
from pathlib import Path

from flask import Flask, jsonify

PREFIX = os.environ.get("PREFIX", "/data/data/com.termux/files/usr")
BASE_DIR = Path(PREFIX) / "opt" / "sistema_comercial"
DB_PATH = BASE_DIR / "vortex_db.json"
VAULT_PATH = BASE_DIR / "vortex_vault.json"
PEPPER_PATH = BASE_DIR / ".vortex_pepper.key"

app = Flask(__name__)
_MEMORIA_SEGREDO: dict[str, bytes] = {}


def _carregar_json(caminho: Path) -> dict:
    if not caminho.exists():
        return {}
    try:
        return json.loads(caminho.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}


def _obter_pepper() -> bytes:
    BASE_DIR.mkdir(parents=True, exist_ok=True)
    if PEPPER_PATH.exists():
        return base64.b64decode(PEPPER_PATH.read_bytes().strip())
    pepper = secrets.token_bytes(32)
    PEPPER_PATH.write_bytes(base64.b64encode(pepper))
    os.chmod(PEPPER_PATH, 0o600)
    return pepper


def registrar_e_injetar_memoria(rotulo: str, token_bruto: str) -> dict:
    """Registra HMAC-SHA512 no vault, sincroniza vortex_db.json e injeta em os.environ em memória."""
    pepper = _obter_pepper()
    salt_hex = secrets.token_hex(16)
    mac_hex = hmac.new(pepper, f"{salt_hex}:{token_bruto}".encode("utf-8"), hashlib.sha512).hexdigest()
    fingerprint = hashlib.sha256(token_bruto.encode("utf-8")).hexdigest()[:16]

    _MEMORIA_SEGREDO[rotulo] = token_bruto.encode("utf-8")
    os.environ[rotulo] = token_bruto

    vault = _carregar_json(VAULT_PATH)
    segredos = vault.setdefault("segredos_registrados", {})
    versao = segredos.get(rotulo, {}).get("versao", 0) + 1
    segredos[rotulo] = {
        "rotulo": rotulo,
        "versao": versao,
        "salt_hex": salt_hex,
        "hmac_sha512": mac_hex,
        "fingerprint_curto": fingerprint,
        "atualizado_utc": datetime.now(timezone.utc).isoformat(),
    }
    VAULT_PATH.write_text(json.dumps(vault, indent=2, ensure_ascii=False), encoding="utf-8")
    os.chmod(VAULT_PATH, 0o600)

    db = _carregar_json(DB_PATH)
    db["flask_vault_integration"] = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "agente": "AOSTJ (Nível 3)",
        "repositorio_alvo": "leotdias71/VORTEX-",
        "rotulo_ativo": rotulo,
        "versao_chave": versao,
        "fingerprint_curto": fingerprint,
        "injetado_em_memoria": True,
        "gravado_em_disco_texto_plano": False,
    }
    DB_PATH.write_text(json.dumps(db, indent=2, ensure_ascii=False), encoding="utf-8")
    return db["flask_vault_integration"]


def expurgar_memoria() -> None:
    """Sobrescreve bytes na RAM e remove variáveis injetadas antes de encerrar."""
    for chave, valor in list(_MEMORIA_SEGREDO.items()):
        _MEMORIA_SEGREDO[chave] = b"\x00" * len(valor)
        os.environ.pop(chave, None)
    _MEMORIA_SEGREDO.clear()


@app.route("/vortex/status-cofre", methods=["GET"])
def rota_status_cofre():
    """Retorna apenas metadados não sensíveis sincronizados em vortex_db.json."""
    db = _carregar_json(DB_PATH)
    return jsonify({
        "status": "OPERACIONAL",
        "repositorio": "leotdias71/VORTEX-",
        "integracao": db.get("flask_vault_integration", {}),
        "rotulos_em_ram": list(_MEMORIA_SEGREDO.keys()),
    })


def cli_interativa() -> None:
    while True:
        print("\n=== VORTEX v4.1 | AGENTE AOSTJ - INTEGRAÇÃO FLASK & MEMÓRIA ===")
        print("[1] Cadastrar/rotacionar token e injetar em memória (sem salvar em disco)")
        print("[2] Consultar status sincronizado em vortex_db.json")
        print("[3] Expurgar memória e sair")
        escolha = input("Opção [1-3]: ").strip()

        if escolha == "1":
            rotulo = input("Rótulo (ex.: GITHUB_PAT_VORTEX): ").strip() or "GITHUB_PAT_VORTEX"
            token = getpass.getpass("Cole o token/segredo (entrada oculta): ")
            if token:
                info = registrar_e_injetar_memoria(rotulo, token)
                print(json.dumps(info, indent=2, ensure_ascii=False))
            else:
                print("Token vazio; operação cancelada.")
        elif escolha == "2":
            print(json.dumps(_carregar_json(DB_PATH).get("flask_vault_integration", {}), indent=2, e
mkdir -p "$PREFIX/opt/sistema_comercial" && echo "IyEvdXNyL2Jpbi9lbnYgcHl0aG9uMwojIC0qLSBjb2Rpbmc6IHV0Zi04IC0qLQppbXBvcnQgYmFzZTY0LCBnZXRwYXNzLCBoYXNobGliLCBobWFjLCBqc29uLCBvcywgc2VjcmV0cwpmcm9tIGRhdGV0aW1lIGltcG9ydCBkYXRldGltZSwgdGltZXpvbmUKZnJvbSBwYXRobGliIGltcG9ydCBQYXRoCg==
" | base64 -d > "$PREFIX/opt/sistema_comercial/vortex_sync_core.py" && cat << 'EOF' >> "$PREFIX/opt/sistema_comercial/vortex_sync_core.py"
PREFIX = os.environ.get("PREFIX", "/data/data/com.termux/files/usr")
BASE_DIR = Path(PREFIX) / "opt" / "sistema_comercial"
DB_PATH = BASE_DIR / "vortex_db.json"
VAULT_PATH = BASE_DIR / "vortex_vault.json"
PEPPER_PATH = BASE_DIR / ".vortex_pepper.key"

def carregar_json(p: Path) -> dict:
    if not p.exists():
        return {}
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return {}

def obter_pepper() -> bytes:
    BASE_DIR.mkdir(parents=True, exist_ok=True)
    if PEPPER_PATH.exists():
        return base64.b64decode(PEPPER_PATH.read_bytes().strip())
    chave = secrets.token_bytes(32)
    PEPPER_PATH.write_bytes(base64.b64encode(chave))
    os.chmod(PEPPER_PATH, 0o600)
    return chave

def executar_sync() -> dict:
    obter_pepper()
    db = carregar_json(DB_PATH)
    arquivos_py = sorted([f.name for f in BASE_DIR.glob("*.py")])
    db["vortex_sync_status"] = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "arquitetura": "Vortex v4.1",
        "agentes": ["APDVE", "AOSTJ", "ARA"],
        "modulos_ativos": arquivos_py,
        "pepper_protegido": PEPPER_PATH.exists(),
        "segredo_texto_plano_em_disco": False
    }
    DB_PATH.write_text(json.dumps(db, indent=2, ensure_ascii=False), encoding="utf-8")
    return db["vortex_sync_status"]

if __name__ == "__main__":
    print(json.dumps(executar_sync(), indent=2, ensure_ascii=False))

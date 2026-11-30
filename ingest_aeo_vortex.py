#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import hashlib
import json
import os
import sys
from datetime import datetime, timezone


def audit_and_sync(manifest_file: str, weights_file: str = None) -> None:
    prefix = os.environ.get("PREFIX", "/data/data/com.termux/files/usr")
    base_dir = os.path.join(prefix, "opt", "sistema_comercial")
    db_path = os.path.join(base_dir, "vortex_db.json")

    if not os.path.exists(manifest_file):
        raise SystemExit(f"[APDVE-ERRO] Manifesto não localizado: {manifest_file}")

    with open(manifest_file, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    # Auditoria AC (Controle de Acesso): Verificação de Hash SHA-256 se pesos presentes
    ac_status = "HASH_REGISTRADO_REMOTO"
    if weights_file and os.path.exists(weights_file):
        with open(weights_file, "rb") as wf:
            local_hash = hashlib.sha256(wf.read()).hexdigest()
        if local_hash != manifest.get("sha256_pesos"):
            raise SystemExit("[AOSTJ-BLOQUEIO] Falha crítica de integridade SHA-256 nos tensores!")
        ac_status = "INTEGRIDADE_SHA256_VERIFICADA"

    # Auditoria AOSTJ (Segurança Arquitetural): Validação de convergência de perda
    if manifest.get("perda_final", 999.0) > manifest.get("perda_inicial", 0.0):
        aostj_status = "ALERTA_DIVERGENCIA_BPTD"
    else:
        aostj_status = "CONVERGENCIA_ESTAVEL"

    db_data = {}
    if os.path.exists(db_path):
        try:
            with open(db_path, "r", encoding="utf-8") as f:
                db_data = json.load(f)
        except json.JSONDecodeError:
            db_data = {}

    db_data["vortex_versao"] = "4.1"
    db_data["aeo_loop_transformer_compilado"] = {
        "telemetria_colab": manifest,
        "auditoria_ac": ac_status,
        "auditoria_aostj": aostj_status,
        "sincronizado_em_utc": datetime.now(timezone.utc).isoformat()
    }

    with open(db_path, "w", encoding="utf-8") as f:
        json.dump(db_data, f, indent=2, ensure_ascii=False)

    print(json.dumps({
        "status": "SYNC_VORTEX_DB_OK",
        "destino": db_path,
        "ac": ac_status,
        "aostj": aostj_status
    }, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    m_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        os.environ.get("PREFIX", "/data/data/com.termux/files/usr"),
        "opt", "sistema_comercial", "vortex_aeo_telemetry.json"
    )
    w_path = sys.argv[2] if len(sys.argv) > 2 else None
    audit_and_sync(m_path, w_path)

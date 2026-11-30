#!/data/data/com.termux/files/usr/bin/python3
import json
import os
import sys
from datetime import datetime, timezone

BASE_DIR = os.path.expandvars("$PREFIX/opt/sistema_comercial")
DB_PATH = os.path.join(BASE_DIR, "vortex_db.json")
TELEMETRY_PATH = os.path.join(BASE_DIR, "cli_telemetry.json")

def load_json(path, default):
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            return default
    return default

def sync_state(event_type="CLI_BRIDGE_SYNC", payload=None):
    db = load_json(DB_PATH, {
        "sistema": "Vortex v4.1",
        "agente_local": "IARA",
        "repositorio": "leotdias71/VORTEX-",
        "historico_eventos": []
    })
    telemetry = load_json(TELEMETRY_PATH, {})
    if telemetry:
        db["ultima_telemetria"] = telemetry

    evento = {
        "timestamp_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "tipo": event_type,
        "dados": payload or {"status": "SINCRONIZADO"}
    }
    db.setdefault("historico_eventos", []).append(evento)
    db["historico_eventos"] = db["historico_eventos"][-50:]

    with open(DB_PATH, "w", encoding="utf-8") as f:
        json.dump(db, f, indent=2, ensure_ascii=False)

    print(f"[OK] vortex_db.json atualizado ({len(db['historico_eventos'])} eventos registados).")

if __name__ == "__main__":
    tipo = sys.argv[1] if len(sys.argv) > 1 else "CLI_BRIDGE_INIT"
    msg = sys.argv[2] if len(sys.argv) > 2 else "Integracao Gemini CLI + Vortex v4.1 ativa"
    sync_state(tipo, {"detalhe": msg})

#!/data/data/com.termux/files/usr/bin/bash
TARGET_DIR="$1"
BASE_DIR="$PREFIX/opt/sistema_comercial"
GUARD_SCRIPT="$BASE_DIR/repos/app-store-compliance/agent-os/hooks/app-store-compliance-guard.sh"
DB_FILE="$BASE_DIR/vortex_db.json"

if [ -z "$TARGET_DIR" ] || [ ! -d "$TARGET_DIR" ]; then
  echo "[ERRO AOSTJ] Diretorio alvo invalido ou nao informado."
  exit 1
fi

RAW_OUTPUT=$(bash "$GUARD_SCRIPT" "$TARGET_DIR" 2>&1)
STATUS="NOT CHECKED"
echo "$RAW_OUTPUT" | grep -q "BLOCKED" && STATUS="BLOCKED"
echo "$RAW_OUTPUT" | grep -q "CLEAR" && STATUS="CLEAR"

python3 - "$DB_FILE" "$TARGET_DIR" "$STATUS" "$RAW_OUTPUT" << 'PYEOF'
import json, sys, os
from datetime import datetime

db_path, target, status, raw = sys.argv[1:5]
data = {}
if os.path.exists(db_path):
    try:
        with open(db_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception:
        data = {}

data.setdefault("auditorias_compliance", []).append({
    "timestamp": datetime.now().isoformat(),
    "agente": "AOSTJ_ARA_N1",
    "alvo": target,
    "status": status,
    "resumo_log": raw[-1500:]
})

with open(db_path, "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2, ensure_ascii=False)

print(f"[VORTEX SYNC OK] Status: {status} | Registrado em: {db_path}")
PYEOF

import json, os, time

db_path = os.path.expandvars("$PREFIX/opt/sistema_comercial/vortex_db.json")
data = {}
if os.path.exists(db_path):
    with open(db_path, "r", encoding="utf-8") as f:
        data = json.load(f)

data["forensic_state"] = {
    "version": "4.1-forensic",
    "updated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    "volatility_order": ["cache_regs", "ram", "network_state", "processes", "disk"],
    "chain_of_custody": [],
    "heisenberg_log": []
}

with open(db_path, "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2, ensure_ascii=False)
print("vortex_db.json atualizado com forensic_state.")

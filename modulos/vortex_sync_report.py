#!/data/data/com.termux/files/usr/bin/python3
import os
import json
from datetime import datetime

PESO_SEV = {"CRITICAL": 3, "HIGH": 2, "MEDIUM": 1, "LOW": 0}

def carregar_db(db_path):
    if not os.path.exists(db_path):
        return {}
    try:
        with open(db_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}

def consolidar():
    base_dir = os.path.expandvars("$PREFIX/opt/sistema_comercial")
    db_path = os.path.join(base_dir, "vortex_db.json")
    db = carregar_db(db_path)

    sast_runs = db.get("iara_sast_scans", [])
    apk_runs = db.get("iara_apk_scans", [])

    itens = []
    for r in sast_runs:
        for a in r.get("achados", r.get("detalhes", [])):
            sev = a.get("severidade", "LOW").upper()
            itens.append({
                "origem": "SAST_DIR",
                "alvo": os.path.basename(r.get("alvo", "")),
                "regra_id": a.get("regra_id", "N/A"),
                "severidade": sev,
                "peso": PESO_SEV.get(sev, 0),
                "descricao": a.get("descricao", "")[:65]
            })

    for r in apk_runs:
        for a in r.get("achados", []):
            sev = a.get("severidade", "LOW").upper()
            itens.append({
                "origem": "APK_TRIAGE",
                "alvo": os.path.basename(r.get("arquivo_apk", "")),
                "regra_id": a.get("regra_id", "N/A"),
                "severidade": sev,
                "peso": PESO_SEV.get(sev, 0),
                "descricao": a.get("descricao", "")[:65]
            })

    itens.sort(key=lambda x: x["peso"], reverse=True)
    total_criticos = sum(1 for i in itens if i["severidade"] == "CRITICAL")
    total_altos = sum(1 for i in itens if i["severidade"] == "HIGH")
    status_global = "BLOCKED" if total_criticos > 0 else ("CLEAR" if (sast_runs or apk_runs) else "NOT CHECKED")

    db["resumo_executivo_vortex"] = {
        "atualizado_em": datetime.now().isoformat(),
        "status_global": status_global,
        "scans_sast": len(sast_runs),
        "scans_apk": len(apk_runs),
        "total_achados_unificados": len(itens),
        "criticos": total_criticos,
        "altos": total_altos,
        "top_riscos": itens[:25]
    }

    with open(db_path, "w", encoding="utf-8") as f:
        json.dump(db, f, indent=2, ensure_ascii=False)

    print(f"STATUS GLOBAL: {status_global} | SAST: {len(sast_runs)} | APK: {len(apk_runs)} | CRITICAL: {total_criticos} | HIGH: {total_altos}")
    print("-" * 105)
    print(f"{'SEV':<8} | {'ORIGEM':<10} | {'REGRA':<12} | {'ALVO':<22} | {'DESCRICAO'}")
    print("-" * 105)
    for row in itens[:15]:
        print(f"{row['severidade']:<8} | {row['origem']:<10} | {row['regra_id']:<12} | {row['alvo']:<22} | {row['descricao']}")

if __name__ == "__main__":
    consolidar()

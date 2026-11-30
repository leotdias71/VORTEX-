#!/usr/bin/env python3
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path


def gerar_sumario(db_path: Path, out_json: Path, out_txt: Path) -> dict:
    db_data = {}
    if db_path.exists():
        try:
            db_data = json.loads(db_path.read_text(encoding="utf-8"))
        except Exception:
            db_data = {}

    sumario = {
        "sistema": "VORTEX",
        "versao": "4.1",
        "gerado_em_utc": datetime.now(timezone.utc).isoformat(),
        "blocos_referenciados": db_data.get("blocos_consolidados", "1_a_10"),
        "status_apdve": db_data.get("status_diagnostico_apdve", "NAO_EXECUTADO"),
        "status_postura_defensiva": db_data.get("status_postura_defensiva", "NAO_EXECUTADO"),
        "ultimo_parecer_bloco10": db_data.get("parecer_bloco10", ""),
        "ultimo_parecer_postura": db_data.get("parecer_postura_defensiva", ""),
    }

    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(sumario, indent=2, ensure_ascii=False), encoding="utf-8")

    linhas_txt = [
        "=== VORTEX v4.1 | SUMARIO EXECUTIVO (BLOCOS 1 A 10) ===",
        f"Data UTC: {sumario['gerado_em_utc']}",
        f"Blocos: {sumario['blocos_referenciados']}",
        f"Diagnostico APDVE: {sumario['status_apdve']}",
        f"Postura defensiva: {sumario['status_postura_defensiva']}",
        f"Parecer Bloco 10: {sumario['ultimo_parecer_bloco10']}",
        f"Parecer Postura: {sumario['ultimo_parecer_postura']}",
    ]
    out_txt.write_text("\n".join(linhas_txt) + "\n", encoding="utf-8")

    db_data.update({
        "sistema": "VORTEX",
        "versao": "4.1",
        "resposta_seq": 24,
        "ultimo_sumario_executivo_utc": sumario["gerado_em_utc"],
        "arquivo_sumario_json": str(out_json),
        "arquivo_sumario_txt": str(out_txt),
    })
    db_path.write_text(json.dumps(db_data, indent=2, ensure_ascii=False), encoding="utf-8")
    return sumario


if __name__ == "__main__":
    p = Path(os.environ.get("PREFIX", "/data/data/com.termux/files/usr")) / "opt" / "sistema_comercial"
    db = Path(sys.argv[1]) if len(sys.argv) > 1 else p / "vortex_db.json"
    oj = Path(sys.argv[2]) if len(sys.argv) > 2 else p / "resumo_executivo" / "sumario_executivo_vortex.json"
    ot = Path(sys.argv[3]) if len(sys.argv) > 3 else p / "resumo_executivo" / "sumario_executivo_vortex.txt"
    print(json.dumps(gerar_sumario(db, oj, ot), indent=2, ensure_ascii=False))

#!/data/data/com.termux/files/usr/bin/env python3
import hashlib
import json
import os
import re
import stat
import sys
from datetime import datetime, timezone
from pathlib import Path

PADRAO_NOME_SENSIVEL = re.compile(r"(?i)(password|passwd|secret|token|api_key|apikey|private_key)")


def sha256_arquivo(caminho: Path) -> str:
    h = hashlib.sha256()
    with caminho.open("rb") as f:
        for bloco in iter(lambda: f.read(65536), b""):
            h.update(bloco)
    return h.hexdigest()


def executar_postura(base_dir: Path, saida_json: Path, db_path: Path) -> dict:
    arquivos_world_writable = []
    arquivos_ocultos = []
    hashes_monitorados = {}

    for raiz, dirs, arquivos in os.walk(base_dir):
        raiz_path = Path(raiz)
        if "snapshots" in raiz_path.parts or "logs" in raiz_path.parts:
            continue

        for d in dirs:
            if d.startswith("."):
                arquivos_ocultos.append(str(raiz_path / d))

        for nome in arquivos:
            arq = raiz_path / nome
            if nome.startswith("."):
                arquivos_ocultos.append(str(arq))
            try:
                modo = arq.stat().st_mode
                if modo & stat.S_IWOTH:
                    arquivos_world_writable.append(str(arq))
                if arq.suffix in {".sh", ".py", ".conf", ".json"} and arq.stat().st_size < 262144:
                    hashes_monitorados[str(arq)] = sha256_arquivo(arq)
            except OSError:
                continue

    vars_sensiveis_nome = [
        k for k in sorted(os.environ.keys()) if PADRAO_NOME_SENSIVEL.search(k)
    ]

    alertas_total = len(arquivos_world_writable) + len(vars_sensiveis_nome)
    status_postura = "POSTURA_SOLIDA" if alertas_total == 0 else "ATENCAO_REQUER_REVISAO"
    timestamp_utc = datetime.now(timezone.utc).isoformat()

    parecer = {
        "sistema": "VORTEX",
        "versao": "4.1",
        "modulo": "AUDITORIA_POSTURA_DEFENSIVA (Blocos 1 a 10)",
        "executado_em_utc": timestamp_utc,
        "diretorio_base": str(base_dir),
        "status_postura": status_postura,
        "contagem_world_writable": len(arquivos_world_writable),
        "arquivos_world_writable": arquivos_world_writable[:30],
        "quantidade_arquivos_ocultos": len(arquivos_ocultos),
        "arquivos_ocultos_amostra": arquivos_ocultos[:30],
        "nomes_variaveis_sensiveis": vars_sensiveis_nome,
        "total_arquivos_com_sha256": len(hashes_monitorados),
        "hashes_sha256_amostra": dict(list(hashes_monitorados.items())[:25]),
    }

    saida_json.parent.mkdir(parents=True, exist_ok=True)
    saida_json.write_text(json.dumps(parecer, indent=2, ensure_ascii=False), encoding="utf-8")

    db_data = {}
    if db_path.exists():
        try:
            db_data = json.loads(db_path.read_text(encoding="utf-8"))
        except Exception:
            db_data = {}

    db_data.update({
        "sistema": "VORTEX",
        "versao": "4.1",
        "resposta_seq": 23,
        "ultima_postura_defensiva_utc": timestamp_utc,
        "status_postura_defensiva": status_postura,
        "parecer_postura_defensiva": str(saida_json),
    })
    db_path.write_text(json.dumps(db_data, indent=2, ensure_ascii=False), encoding="utf-8")
    return parecer


if __name__ == "__main__":
    p = Path(os.environ.get("PREFIX", "/data/data/com.termux/files/usr")) / "opt" / "sistema_comercial"
    base = Path(sys.argv[1]) if len(sys.argv) > 1 else p
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else p / "postura_defensiva" / "parecer_postura_defensiva.json"
    db = Path(sys.argv[3]) if len(sys.argv) > 3 else p / "vortex_db.json"
    print(json.dumps(executar_postura(base, out, db), indent=2, ensure_ascii=False))

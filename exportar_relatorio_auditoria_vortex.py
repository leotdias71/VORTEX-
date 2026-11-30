import hashlib
import importlib.util
import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict

BASE_DIR = Path(os.environ.get("PREFIX", "")) / "opt/sistema_comercial"
STATUS_SCRIPT = BASE_DIR / "status_final_vortex.py"
RELATORIOS_DIR = BASE_DIR / "relatorios_auditoria"
AMOSTRA_PATH = BASE_DIR / "lote_entrada/amostra_vortex.jsonl"
DB_PATH = BASE_DIR / "vortex_db.json"
SNAPSHOTS_DIR = BASE_DIR / "snapshots"


def sha256_arquivo(caminho: Path) -> str:
    h = hashlib.sha256()
    with open(caminho, "rb") as f:
        for bloco in iter(lambda: f.read(65536), b""):
            h.update(bloco)
    return h.hexdigest()


def escrever_atomico_bytes(destino: Path, conteudo: bytes) -> None:
    destino.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = destino.with_name(f".{destino.name}.tmp.{os.getpid()}")
    with open(tmp_path, "wb") as f:
        f.write(conteudo)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp_path, destino)


def obter_status_final() -> Dict[str, Any]:
    if STATUS_SCRIPT.exists() and STATUS_SCRIPT.is_file():
        spec = importlib.util.spec_from_file_location("status_final_vortex", str(STATUS_SCRIPT))
        if spec and spec.loader:
            modulo = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(modulo)
            if hasattr(modulo, "verificar_status_final"):
                return modulo.verificar_status_final()

    amostra_existe = AMOSTRA_PATH.exists() and AMOSTRA_PATH.is_file()
    db_existe = DB_PATH.exists() and DB_PATH.is_file()
    snaps = sorted(
        [p.name for p in SNAPSHOTS_DIR.iterdir() if p.is_dir() and p.name.startswith("snap_")]
    ) if SNAPSHOTS_DIR.exists() else []

    return {
        "status_final_vortex": "OK" if (amostra_existe and db_existe) else "ATENCAO",
        "timestamp_verificacao": int(time.time()),
        "diretorio_base": str(BASE_DIR),
        "amostra_vortex": {
            "caminho": str(AMOSTRA_PATH),
            "presente": amostra_existe,
            "sha256": sha256_arquivo(AMOSTRA_PATH) if amostra_existe else None,
        },
        "vortex_db": {
            "caminho": str(DB_PATH),
            "presente": db_existe,
            "sha256": sha256_arquivo(DB_PATH) if db_existe else None,
        },
        "snapshots_ativos": {
            "diretorio_snapshots": str(SNAPSHOTS_DIR),
            "total_snapshots": len(snaps),
            "snapshots": [{"snapshot_id": nome} for nome in snaps],
        },
    }


def exportar_relatorio() -> Dict[str, Any]:
    RELATORIOS_DIR.mkdir(parents=True, exist_ok=True)
    agora_epoch = int(time.time())
    agora_iso = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    nome_relatorio = f"relatorio_{agora_iso}_{agora_epoch}.json"
    caminho_relatorio = RELATORIOS_DIR / nome_relatorio

    dados_status = obter_status_final()
    payload = {
        "relatorio_id": nome_relatorio,
        "timestamp_utc_iso": agora_iso,
        "timestamp_epoch": agora_epoch,
        "diretorio_base": str(BASE_DIR),
        "diagnostico": dados_status,
    }
    raw_bytes = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
    escrever_atomico_bytes(caminho_relatorio, raw_bytes)

    return {
        "status_exportacao": "CONCLUIDO",
        "arquivo_relatorio": str(caminho_relatorio),
        "tamanho_bytes": caminho_relatorio.stat().st_size,
        "sha256_relatorio": sha256_arquivo(caminho_relatorio),
        "status_diagnostico": dados_status.get("status_final_vortex"),
    }


if __name__ == "__main__":
    print(json.dumps(exportar_relatorio(), ensure_ascii=False, indent=2))

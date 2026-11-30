import hashlib
import json
import os
import time
from pathlib import Path
from typing import Any, Dict, List

BASE_DIR = Path(os.environ.get("PREFIX", "")) / "opt/sistema_comercial"
AMOSTRA_PATH = BASE_DIR / "lote_entrada/amostra_vortex.jsonl"
DB_PATH = BASE_DIR / "vortex_db.json"
SNAPSHOTS_DIR = BASE_DIR / "snapshots"


def sha256_arquivo(caminho: Path) -> str:
    h = hashlib.sha256()
    with open(caminho, "rb") as f:
        for bloco in iter(lambda: f.read(65536), b""):
            h.update(bloco)
    return h.hexdigest()


def inspecionar_alvo(caminho: Path) -> Dict[str, Any]:
    if not caminho.exists() or not caminho.is_file():
        return {
            "caminho": str(caminho),
            "presente": False,
            "tamanho_bytes": 0,
            "sha256": None,
        }
    return {
        "caminho": str(caminho),
        "presente": True,
        "tamanho_bytes": caminho.stat().st_size,
        "sha256": sha256_arquivo(caminho),
    }


def verificar_snapshots() -> Dict[str, Any]:
    if not SNAPSHOTS_DIR.exists() or not SNAPSHOTS_DIR.is_dir():
        return {
            "diretorio_snapshots": str(SNAPSHOTS_DIR),
            "total_snapshots": 0,
            "snapshots": [],
        }

    dirs_snap = sorted(
        [p for p in SNAPSHOTS_DIR.iterdir() if p.is_dir() and p.name.startswith("snap_")],
        key=lambda p: p.name,
    )
    relatorio_snaps: List[Dict[str, Any]] = []

    for snap_dir in dirs_snap:
        manifesto_path = snap_dir / "manifesto_snapshot.json"
        if not manifesto_path.exists() or not manifesto_path.is_file():
            relatorio_snaps.append({
                "snapshot_id": snap_dir.name,
                "status_integridade": "MANIFESTO_AUSENTE",
                "arquivos": [],
            })
            continue

        try:
            manifesto = json.loads(manifesto_path.read_text(encoding="utf-8"))
        except Exception as exc:
            relatorio_snaps.append({
                "snapshot_id": snap_dir.name,
                "status_integridade": f"MANIFESTO_INVALIDO: {exc}",
                "arquivos": [],
            })
            continue

        arquivados_meta = manifesto.get("arquivos_arquivados", {})
        itens_verificados: List[Dict[str, Any]] = []
        todos_ok = True

        for _, meta in arquivados_meta.items():
            nome_arq = str(meta.get("arquivo", ""))
            hash_esperado = str(meta.get("sha256", "")).strip().lower()
            alvo_snap = snap_dir / nome_arq
            if not alvo_snap.exists() or not alvo_snap.is_file():
                todos_ok = False
                itens_verificados.append({
                    "arquivo": nome_arq,
                    "presente": False,
                    "hash_esperado": hash_esperado,
                    "hash_atual": None,
                    "integro": False,
                })
                continue

            hash_atual = sha256_arquivo(alvo_snap)
            integro = hash_atual == hash_esperado
            if not integro:
                todos_ok = False
            itens_verificados.append({
                "arquivo": nome_arq,
                "presente": True,
                "tamanho_bytes": alvo_snap.stat().st_size,
                "hash_esperado": hash_esperado,
                "hash_atual": hash_atual,
                "integro": integro,
            })

        relatorio_snaps.append({
            "snapshot_id": snap_dir.name,
            "timestamp_utc_iso": manifesto.get("timestamp_utc_iso"),
            "status_integridade": "OK" if todos_ok else "DIVERGENCIA_SHA256",
            "arquivos": itens_verificados,
        })

    return {
        "diretorio_snapshots": str(SNAPSHOTS_DIR),
        "total_snapshots": len(relatorio_snaps),
        "snapshots": relatorio_snaps,
    }


def verificar_status_final() -> Dict[str, Any]:
    amostra_info = inspecionar_alvo(AMOSTRA_PATH)
    db_info = inspecionar_alvo(DB_PATH)
    snaps_info = verificar_snapshots()

    snaps_ok = all(s.get("status_integridade") == "OK" for s in snaps_info["snapshots"])
    estado_geral = "OK" if (amostra_info["presente"] and db_info["presente"] and snaps_ok) else "ATENCAO"

    return {
        "status_final_vortex": estado_geral,
        "timestamp_verificacao": int(time.time()),
        "diretorio_base": str(BASE_DIR),
        "amostra_vortex": amostra_info,
        "vortex_db": db_info,
        "snapshots_ativos": snaps_info,
    }


if __name__ == "__main__":
    print(json.dumps(verificar_status_final(), ensure_ascii=False, indent=2))

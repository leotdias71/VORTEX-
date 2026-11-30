import hashlib
import json
import os
import shutil
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

BASE_DIR = Path(os.environ.get("PREFIX", "")) / "opt/sistema_comercial"
SYNTH_BIN = BASE_DIR / "sintese_sem_perda.vortex.bin"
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


def copiar_atomico(origem: Path, destino: Path) -> Dict[str, Any]:
    destino.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = destino.with_name(f".{destino.name}.tmp.{os.getpid()}")
    with open(origem, "rb") as src, open(tmp_path, "wb") as dst:
        shutil.copyfileobj(src, dst, length=65536)
        dst.flush()
        os.fsync(dst.fileno())
    os.replace(tmp_path, destino)
    return {
        "arquivo": destino.name,
        "tamanho_bytes": destino.stat().st_size,
        "sha256": sha256_arquivo(destino),
    }


def rotacionar_snapshots(manter_n: int = 10) -> Dict[str, Any]:
    if manter_n < 1:
        raise ValueError("O parâmetro manter_n deve ser maior ou igual a 1.")

    SNAPSHOTS_DIR.mkdir(parents=True, exist_ok=True)
    agora_epoch = int(time.time())
    agora_iso = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    snap_dir = SNAPSHOTS_DIR / f"snap_{agora_iso}_{agora_epoch}"
    snap_dir.mkdir(parents=True, exist_ok=False)

    arquivados: Dict[str, Any] = {}
    ausentes: List[str] = []

    if SYNTH_BIN.exists() and SYNTH_BIN.is_file():
        arquivados["sintese_bin"] = copiar_atomico(SYNTH_BIN, snap_dir / SYNTH_BIN.name)
    else:
        ausentes.append(SYNTH_BIN.name)

    if DB_PATH.exists() and DB_PATH.is_file():
        arquivados["vortex_db"] = copiar_atomico(DB_PATH, snap_dir / DB_PATH.name)
    else:
        ausentes.append(DB_PATH.name)

    manifesto = {
        "snapshot_id": snap_dir.name,
        "timestamp_utc_iso": agora_iso,
        "timestamp_epoch": agora_epoch,
        "diretorio_snapshot": str(snap_dir),
        "arquivos_arquivados": arquivados,
        "arquivos_ausentes": ausentes,
    }
    escrever_atomico_bytes(
        snap_dir / "manifesto_snapshot.json",
        json.dumps(manifesto, ensure_ascii=False, indent=2).encode("utf-8"),
    )

    dirs_snap = sorted(
        [p for p in SNAPSHOTS_DIR.iterdir() if p.is_dir() and p.name.startswith("snap_")],
        key=lambda p: p.name,
    )
    removidos: List[str] = []
    if len(dirs_snap) > manter_n:
        excedentes = dirs_snap[: len(dirs_snap) - manter_n]
        for antigo in excedentes:
            shutil.rmtree(antigo)
            removidos.append(antigo.name)

    snapshots_restantes = sorted(
        [p.name for p in SNAPSHOTS_DIR.iterdir() if p.is_dir() and p.name.startswith("snap_")]
    )

    return {
        "status_rotacao": "CONCLUIDO",
        "snapshot_criado": snap_dir.name,
        "manter_n": manter_n,
        "arquivados": arquivados,
        "arquivos_ausentes": ausentes,
        "snapshots_removidos": removidos,
        "total_snapshots_ativos": len(snapshots_restantes),
        "snapshots_ativos": snapshots_restantes,
    }


if __name__ == "__main__":
    print(json.dumps(rotacionar_snapshots(manter_n=10), ensure_ascii=False, indent=2))

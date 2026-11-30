import hashlib
import json
import os
import shutil
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

BASE_DIR = Path(os.environ.get("PREFIX", "")) / "opt/sistema_comercial"
SNAPSHOTS_DIR = BASE_DIR / "snapshots"
SYNTH_BIN = BASE_DIR / "sintese_sem_perda.vortex.bin"
DB_PATH = BASE_DIR / "vortex_db.json"


def sha256_arquivo(caminho: Path) -> str:
    h = hashlib.sha256()
    with open(caminho, "rb") as f:
        for bloco in iter(lambda: f.read(65536), b""):
            h.update(bloco)
    return h.hexdigest()


def copiar_atomico(origem: Path, destino: Path) -> None:
    destino.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = destino.with_name(f".{destino.name}.tmp.{os.getpid()}")
    with open(origem, "rb") as src, open(tmp_path, "wb") as dst:
        shutil.copyfileobj(src, dst, length=65536)
        dst.flush()
        os.fsync(dst.fileno())
    os.replace(tmp_path, destino)


def listar_snapshots() -> List[str]:
    if not SNAPSHOTS_DIR.exists():
        return []
    return sorted(
        [p.name for p in SNAPSHOTS_DIR.iterdir() if p.is_dir() and p.name.startswith("snap_")]
    )


def restaurar_snapshot(nome_snapshot: Optional[str] = None) -> Dict[str, Any]:
    disponiveis = listar_snapshots()
    if not disponiveis:
        return {
            "status_restauracao": "SEM_SNAPSHOTS",
            "diretorio_snapshots": str(SNAPSHOTS_DIR),
            "snapshots_disponiveis": [],
        }

    alvo_nome = nome_snapshot.strip() if nome_snapshot else disponiveis[-1]
    snap_dir = SNAPSHOTS_DIR / alvo_nome
    if not snap_dir.exists() or not snap_dir.is_dir():
        raise FileNotFoundError(f"Snapshot não encontrado: {snap_dir}")

    manifesto_path = snap_dir / "manifesto_snapshot.json"
    if not manifesto_path.exists():
        raise FileNotFoundError(f"Manifesto ausente no snapshot: {manifesto_path}")

    manifesto = json.loads(manifesto_path.read_text(encoding="utf-8"))
    arquivados = manifesto.get("arquivos_arquivados", {})

    arquivos_validados: List[str] = []
    for chave, info in arquivados.items():
        nome_arq = info.get("arquivo")
        hash_esperado = str(info.get("sha256", "")).strip().lower()
        if not nome_arq or not hash_esperado:
            raise ValueError(f"Entrada de manifesto incompleta para '{chave}'.")
        origem_arq = snap_dir / nome_arq
        if not origem_arq.exists() or not origem_arq.is_file():
            raise FileNotFoundError(f"Arquivo do snapshot ausente: {origem_arq}")
        hash_atual = sha256_arquivo(origem_arq)
        if hash_atual != hash_esperado:
            raise ValueError(
                f"Falha de integridade SHA-256 em {nome_arq}: calculado={hash_atual} != manifesto={hash_esperado}"
            )
        destino_arq = BASE_DIR / nome_arq
        copiar_atomico(origem_arq, destino_arq)
        arquivos_validados.append(nome_arq)

    return {
        "status_restauracao": "CONCLUIDO",
        "snapshot_restaurado": alvo_nome,
        "arquivos_restaurados": arquivos_validados,
        "snapshots_disponiveis": disponiveis,
    }


if __name__ == "__main__":
    escolha = sys.argv[1] if len(sys.argv) > 1 else None
    print(json.dumps(restaurar_snapshot(escolha), ensure_ascii=False, indent=2))

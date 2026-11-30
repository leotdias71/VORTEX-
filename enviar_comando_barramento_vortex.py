import argparse
import hashlib
import json
import os
import time
from pathlib import Path
from typing import Any, Dict

BASE_DIR = Path(os.environ.get("PREFIX", "")) / "opt/sistema_comercial"
TMP_DIR = Path(os.environ.get("TMPDIR", str(Path(os.environ.get("PREFIX", "")) / "tmp")))
BARRAMENTO_JSON = BASE_DIR / "barramento_vortex.json"
FILA_JSONL = BASE_DIR / "fila_comandos_vortex.jsonl"
FIFO_PATH = TMP_DIR / "vortex_termux.fifo"
COMANDOS_VALIDOS = {"S", "SYNC", "DIAG"}


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def escrever_atomico_bytes(destino: Path, conteudo: bytes) -> None:
    destino.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = destino.with_name(f".{destino.name}.tmp.{os.getpid()}")
    with open(tmp_path, "wb") as f:
        f.write(conteudo)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp_path, destino)


def anexar_fila_jsonl(evento: Dict[str, Any]) -> None:
    FILA_JSONL.parent.mkdir(parents=True, exist_ok=True)
    linha = (json.dumps(evento, ensure_ascii=False) + "\n").encode("utf-8")
    with open(FILA_JSONL, "ab") as f:
        f.write(linha)
        f.flush()
        os.fsync(f.fileno())


def tentar_enviar_fifo(fifo_file: Path, comando_norm: str) -> bool:
    if not fifo_file.exists():
        return False
    fd = -1
    try:
        fd = os.open(str(fifo_file), os.O_WRONLY | os.O_NONBLOCK)
        payload = (comando_norm + "\n").encode("utf-8")
        os.write(fd, payload)
        return True
    except OSError:
        return False
    finally:
        if fd >= 0:
            try:
                os.close(fd)
            except OSError:
                pass


def enviar_comando(comando: str) -> Dict[str, Any]:
    cmd_norm = comando.strip().upper()
    if cmd_norm not in COMANDOS_VALIDOS:
        raise ValueError(f"Comando inválido '{comando}'. Use um de: {sorted(COMANDOS_VALIDOS)}")

    agora = int(time.time())
    entregue_fifo = tentar_enviar_fifo(FIFO_PATH, cmd_norm)

    evento = {
        "timestamp_epoch": agora,
        "comando": cmd_norm,
        "entregue_fifo_direto": entregue_fifo,
        "fallback_fila_jsonl": str(FILA_JSONL),
    }
    anexar_fila_jsonl(evento)

    if BARRAMENTO_JSON.exists() and BARRAMENTO_JSON.is_file():
        estado = json.loads(BARRAMENTO_JSON.read_text(encoding="utf-8"))
    else:
        estado = {
            "protocolo": "VORTEX-v4.1-TURBO-BUS",
            "ambiente": "TERMUX",
            "caminho_persistencia": str(BASE_DIR),
        }

    estado["ultimo_comando_disparado"] = cmd_norm
    estado["ultimo_disparo_epoch"] = agora
    estado["ultimo_disparo_fifo_direto"] = entregue_fifo
    estado["fila_comandos_jsonl"] = str(FILA_JSONL)

    raw_estado = json.dumps(estado, ensure_ascii=False, indent=2).encode("utf-8")
    escrever_atomico_bytes(BARRAMENTO_JSON, raw_estado)

    return {
        "status_disparo": "REGISTRADO_E_SINCRONIZADO",
        "comando": cmd_norm,
        "timestamp_epoch": agora,
        "entregue_fifo_direto": entregue_fifo,
        "fila_jsonl": str(FILA_JSONL),
        "barramento_json": str(BARRAMENTO_JSON),
        "sha256_barramento": sha256_bytes(raw_estado),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Envia comando rápido ao barramento Vortex no Termux.")
    parser.add_argument("--cmd", type=str, default="S", help="Comando a enviar: S, SYNC ou DIAG")
    args = parser.parse_args()
    print(json.dumps(enviar_comando(args.cmd), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

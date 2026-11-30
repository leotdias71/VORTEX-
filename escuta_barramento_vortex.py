import argparse
import hashlib
import json
import os
import time
from pathlib import Path
from typing import Any, Dict, List

BASE_DIR = Path(os.environ.get("PREFIX", "")) / "opt/sistema_comercial"
TMP_DIR = Path(os.environ.get("TMPDIR", str(Path(os.environ.get("PREFIX", "")) / "tmp")))
BARRAMENTO_JSON = BASE_DIR / "barramento_vortex.json"
FIFO_PATH = TMP_DIR / "vortex_termux.fifo"
DB_PATH = BASE_DIR / "vortex_db.json"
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


def ler_fifo_nao_bloqueante(fifo_file: Path) -> List[str]:
    if not fifo_file.exists():
        return []
    fd = -1
    try:
        fd = os.open(str(fifo_file), os.O_RDONLY | os.O_NONBLOCK)
        chunks: List[bytes] = []
        while True:
            try:
                bloco = os.read(fd, 4096)
                if not bloco:
                    break
                chunks.append(bloco)
            except BlockingIOError:
                break
        texto = b"".join(chunks).decode("utf-8", errors="replace")
        return [linha.strip() for linha in texto.splitlines() if linha.strip()]
    except OSError:
        return []
    finally:
        if fd >= 0:
            try:
                os.close(fd)
            except OSError:
                pass


def ler_estado_barramento(barramento_file: Path) -> Dict[str, Any]:
    if not barramento_file.exists() or not barramento_file.is_file():
        return {"presente": False, "caminho": str(barramento_file), "sha256": None, "dados": None}
    raw = barramento_file.read_bytes()
    return {
        "presente": True,
        "caminho": str(barramento_file),
        "sha256": sha256_bytes(raw),
        "dados": json.loads(raw.decode("utf-8")),
    }


def registrar_eventos_db(eventos: List[Dict[str, Any]], hash_barramento: str | None) -> None:
    if not eventos:
        return
    if DB_PATH.exists() and DB_PATH.is_file():
        db = json.loads(DB_PATH.read_text(encoding="utf-8"))
    else:
        db = {
            "sistema": "Vortex",
            "versao": "4.1",
            "caminho_persistencia": str(BASE_DIR),
        }
    hist = db.get("eventos_barramento", [])
    if not isinstance(hist, list):
        hist = []
    hist.extend(eventos)
    db["eventos_barramento"] = hist[-100:]
    if hash_barramento:
        db["ultimo_hash_barramento"] = hash_barramento
    db["atualizado_em"] = int(time.time())
    escrever_atomico_bytes(DB_PATH, json.dumps(db, ensure_ascii=False, indent=2).encode("utf-8"))


def escutar_barramento(ciclos: int = 3, intervalo_seg: float = 0.25) -> Dict[str, Any]:
    estado = ler_estado_barramento(BARRAMENTO_JSON)
    mensagens_coletadas: List[Dict[str, Any]] = []

    for _ in range(max(1, ciclos)):
        linhas = ler_fifo_nao_bloqueante(FIFO_PATH)
        for cmd in linhas:
            cmd_norm = cmd.upper()
            valido = cmd_norm in COMANDOS_VALIDOS
            mensagens_coletadas.append({
                "timestamp": int(time.time()),
                "comando_bruto": cmd,
                "comando_normalizado": cmd_norm,
                "comando_reconhecido": valido,
                "origem": "fifo_termux",
            })
        if ciclos > 1:
            time.sleep(intervalo_seg)

    registrar_eventos_db(mensagens_coletadas, estado.get("sha256"))

    return {
        "status_escuta": "CONCLUIDO",
        "ciclos_verificados": max(1, ciclos),
        "barramento_presente": estado["presente"],
        "sha256_barramento": estado["sha256"],
        "fifo_caminho": str(FIFO_PATH),
        "fifo_existe": FIFO_PATH.exists(),
        "eventos_fifo_capturados": len(mensagens_coletadas),
        "eventos": mensagens_coletadas,
        "comandos_suportados": sorted(COMANDOS_VALIDOS),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Escuta leve do barramento JSON e FIFO no Termux.")
    parser.add_argument("--ciclos", type=int, default=3, help="Número de ciclos de sondagem não bloqueante")
    parser.add_argument("--intervalo", type=float, default=0.25, help="Intervalo em segundos entre ciclos")
    args = parser.parse_args()
    print(json.dumps(escutar_barramento(ciclos=args.ciclos, intervalo_seg=args.intervalo), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

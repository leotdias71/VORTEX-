import argparse
import hashlib
import json
import lzma
import os
from pathlib import Path
from typing import Any, Dict, Optional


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


def comprimir_alvo(caminho_alvo: Path, preset: int = 9) -> Dict[str, Any]:
    if not caminho_alvo.exists() or not caminho_alvo.is_file():
        raise FileNotFoundError(f"Arquivo alvo não encontrado: {caminho_alvo}")
    raw_bytes = caminho_alvo.read_bytes()
    hash_original = sha256_bytes(raw_bytes)
    comprimido = lzma.compress(raw_bytes, format=lzma.FORMAT_XZ, preset=preset)
    pacote = hash_original.encode("ascii") + comprimido
    saida_bin = caminho_alvo.with_name(f"{caminho_alvo.name}.vortex.bin")
    escrever_atomico_bytes(saida_bin, pacote)
    return {
        "status_compressao": "CONCLUIDO_SEM_PERDA",
        "arquivo_origem": str(caminho_alvo),
        "arquivo_vortex_bin": str(saida_bin),
        "bytes_originais": len(raw_bytes),
        "bytes_comprimidos": len(pacote),
        "sha256_original": hash_original,
    }


def restaurar_alvo(caminho_bin: Path, destino_saida: Optional[Path] = None) -> Dict[str, Any]:
    if not caminho_bin.exists() or not caminho_bin.is_file():
        raise FileNotFoundError(f"Pacote .vortex.bin não encontrado: {caminho_bin}")
    pacote = caminho_bin.read_bytes()
    if len(pacote) <= 64:
        raise ValueError("Pacote .vortex.bin inválido (cabeçalho SHA-256 ausente).")
    hash_embutido = pacote[:64].decode("ascii").strip().lower()
    raw_restaurado = lzma.decompress(pacote[64:])
    hash_calculado = sha256_bytes(raw_restaurado)
    if hash_calculado != hash_embutido:
        raise ValueError(f"Falha de integridade SHA-256: {hash_calculado} != {hash_embutido}")
    if destino_saida is not None:
        saida_final = destino_saida
    else:
        nome_base = caminho_bin.name
        if nome_base.endswith(".vortex.bin"):
            nome_base = nome_base[: -len(".vortex.bin")]
        saida_final = caminho_bin.with_name(f"{nome_base}.restaurado")
    escrever_atomico_bytes(saida_final, raw_restaurado)
    return {
        "status_restauracao": "INTEGRO_SEM_PERDA",
        "arquivo_vortex_bin": str(caminho_bin),
        "arquivo_restaurado": str(saida_final),
        "bytes_restaurados": len(raw_restaurado),
        "sha256_validado": hash_calculado,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Compressão e restauração sem perda Vortex.")
    parser.add_argument("--comprimir", type=str)
    parser.add_argument("--restaurar", type=str)
    parser.add_argument("--saida", type=str)
    args = parser.parse_args()
    saida: Dict[str, Any] = {}
    if args.comprimir:
        saida["compressao"] = comprimir_alvo(Path(args.comprimir), preset=9)
    if args.restaurar:
        saida["restauracao"] = restaurar_alvo(Path(args.restaurar), Path(args.saida) if args.saida else None)
    print(json.dumps(saida, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

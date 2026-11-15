#!/usr/bin/env python3
"""
Barramento SHA-256 em Cascata Blindado contra Deadlock de I/O (S_ISREG + SIGALRM)
Arquitetura: Vortex v4.1 | Ambiente: Termux Android
"""
import hashlib
import json
import os
import signal
import stat
import sys
import time
from datetime import datetime, timezone

CHUNK_SIZE = 65536
GENESIS_SEED = "0" * 64
TIMEOUT_POR_ARQUIVO_SEG = 2
MAX_ARQUIVOS = 1000
MAX_TAMANHO_BYTES = 50 * 1024 * 1024  # 50 MB máximo por arquivo
DIRS_BLOQUEADOS = {".git", "__pycache__", "node_modules", "storage", "proc", "sys", "dev", ".cache", "tmp"}

class TimeoutLeituraError(Exception):
    pass

def _handler_timeout(signum, frame):
    raise TimeoutLeituraError("Tempo limite excedido na leitura do arquivo.")

def ler_sha256_com_timeout(caminho_completo: str) -> str:
    signal.signal(signal.SIGALRM, _handler_timeout)
    signal.alarm(TIMEOUT_POR_ARQUIVO_SEG)
    try:
        hasher = hashlib.sha256()
        with open(caminho_completo, "rb") as f:
            while True:
                bloco = f.read(CHUNK_SIZE)
                if not bloco:
                    break
                hasher.update(bloco)
        return hasher.hexdigest()
    finally:
        signal.alarm(0)

def executar_cascata(diretorio_alvo: str, arquivo_saida: str) -> None:
    inicio_exec = time.monotonic()
    raiz = os.path.abspath(diretorio_alvo)
    saida = os.path.abspath(arquivo_saida)

    if not os.path.isdir(raiz):
        print(f"[ERRO] Diretório inexistente: {raiz}", file=sys.stderr)
        sys.exit(1)

    arquivos_validos = []
    for root, dirs, files in os.walk(raiz, topdown=True, followlinks=False):
        dirs[:] = sorted([
            d for d in dirs
            if d not in DIRS_BLOQUEADOS and not os.path.islink(os.path.join(root, d))
        ])
        for nome in sorted(files):
            caminho = os.path.join(root, nome)
            if caminho == saida:
                continue
            try:
                # lstat não segue symlinks e revela o tipo real do inode
                st = os.lstat(caminho)
                # Filtra ESTRITAMENTE arquivos regulares (bloqueia FIFO, Socket, Symlink, Device)
                if not stat.S_ISREG(st.st_mode):
                    continue
                if st.st_size > MAX_TAMANHO_BYTES:
                    continue
                arquivos_validos.append((caminho, st.st_size))
            except OSError:
                continue

            if len(arquivos_validos) >= MAX_ARQUIVOS:
                break
        if len(arquivos_validos) >= MAX_ARQUIVOS:
            break

    hash_anterior = GENESIS_SEED
    cadeia = []
    ignorados_timeout = 0

    for idx, (caminho, tamanho) in enumerate(arquivos_validos, start=1):
        relativo = os.path.relpath(caminho, raiz)
        try:
            hash_ind = ler_sha256_com_timeout(caminho)
        except (TimeoutLeituraError, PermissionError, OSError):
            ignorados_timeout += 1
            continue

        combinador = hashlib.sha256()
        combinador.update(hash_anterior.encode("utf-8"))
        combinador.update(hash_ind.encode("utf-8"))
        combinador.update(relativo.encode("utf-8"))
        hash_cascata = combinador.hexdigest()

        cadeia.append({
            "ordem": len(cadeia) + 1,
            "arquivo": relativo,
            "bytes": tamanho,
            "sha256_individual": hash_ind,
            "sha256_anterior": hash_anterior,
            "sha256_cascata": hash_cascata
        })
        hash_anterior = hash_cascata

    duracao = round(time.monotonic() - inicio_exec, 4)
    manifesto = {
        "protocolo": "VORTEX_SHA256_CASCADE_BUS_V3_ANTIDEADLOCK",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "diretorio_auditado": raiz,
        "tempo_execucao_segundos": duracao,
        "total_arquivos": len(cadeia),
        "ignorados_io_timeout": ignorados_timeout,
        "genesis_seed": GENESIS_SEED,
        "hash_mestre_final": hash_anterior,
        "cadeia": cadeia
    }

    with open(saida, "w", encoding="utf-8") as f_out:
        json.dump(manifesto, f_out, indent=2, ensure_ascii=False)

    print("=== [CASCATA SHA-256 FINALIZADA COM SUCESSO] ===")
    print(f"Diretório auditado : {raiz}")
    print(f"Tempo total        : {duracao}s")
    print(f"Arquivos validados : {len(cadeia)} | Ignorados (I/O): {ignorados_timeout}")
    print(f"Hash Mestre Final  : {hash_anterior}")

if __name__ == "__main__":
    base = os.path.join(os.environ.get("PREFIX", "/data/data/com.termux/files/usr"), "opt", "sistema_comercial")
    alvo_dir = sys.argv[1] if len(sys.argv) > 1 else base
    out_file = sys.argv[2] if len(sys.argv) > 2 else os.path.join(base, "manifesto_sha256_cascata.json")
    executar_cascata(alvo_dir, out_file)

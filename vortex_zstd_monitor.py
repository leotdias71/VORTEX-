#!/usr/bin/env python3
# Path: $PREFIX/opt/sistema_comercial/vortex_zstd_monitor.py

import os
import time
import subprocess
import hashlib

TARGET_DIR = os.path.expandvars("$PREFIX/opt/sistema_comercial")
SIZE_LIMIT_MB = 50
SIZE_LIMIT_BYTES = SIZE_LIMIT_MB * 1024 * 1024

def get_file_sha256(filepath: str) -> str:
    sha256_hash = hashlib.sha256()
    with open(filepath, "rb") as f:
        for byte_block in iter(lambda: f.read(4096), b""):
            sha256_hash.update(byte_block)
    return sha256_hash.hexdigest()

def monitor_and_compress():
    print(f"=== [VORTEX v4.1 - MONITOR ZSTD ATIVO] ===")
    print(f"[+] Diretorio auditado: {TARGET_DIR}")
    print(f"[+] Limite de tamanho: {SIZE_LIMIT_MB} MB")

    while True:
        for root, _, files in os.walk(TARGET_DIR):
            for file in files:
                if file.endswith(".zst") or file.endswith(".sha256"):
                    continue

                filepath = os.path.join(root, file)
                try:
                    file_size = os.path.getsize(filepath)
                    if file_size > SIZE_LIMIT_BYTES:
                        print(f"\n[!] Ficheiro detectado acima do limite: {file} ({file_size / (1024*1024):.2f} MB)")
                        file_hash = get_file_sha256(filepath)
                        print(f"[+] SHA256 pre-compactacao: {file_hash}")

                        zstd_cmd = f"zstd --rm -9 '{filepath}'"
                        res = subprocess.run(zstd_cmd, shell=True, capture_output=True, text=True)

                        if res.returncode == 0:
                            compressed_path = filepath + ".zst"
                            print(f"[✔] Ficheiro compactado com sucesso: {compressed_path}")
                        else:
                            print(f"[✘] Erro na compactacao zstd: {res.stderr}")
                except Exception:
                    pass

        time.sleep(30)

if __name__ == "__main__":
    monitor_and_compress()

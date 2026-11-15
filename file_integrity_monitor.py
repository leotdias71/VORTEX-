#!/usr/bin/env python3
import os, sys, hashlib

def calculate_sha256(filepath):
    sha256 = hashlib.sha256()
    try:
        with open(filepath, 'rb') as f:
            while True:
                block = f.read(65536)
                if not block: break
                sha256.update(block)
        return sha256.hexdigest()
    except (KeyboardInterrupt, SystemExit):
        sys.exit(0)
    except Exception:
        return None

def verify_integrity(target_dir):
    if not os.path.exists(target_dir): return
    for root, _, files in os.walk(target_dir):
        for file in files:
            h = calculate_sha256(os.path.join(root, file))
            if h: print(f"[SHA256] {file}: {h[:16]}...")

if __name__ == "__main__":
    verify_integrity(os.path.expandvars("$PREFIX/opt/sistema_comercial"))

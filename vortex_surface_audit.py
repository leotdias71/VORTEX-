#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import re
import json
import socket
import stat
from datetime import datetime, timezone
from pathlib import Path

BASE_DIR = Path(os.environ.get("PREFIX", "/data/data/com.termux/files/usr")) / "opt" / "sistema_comercial"
PORTS_TO_CHECK = [5000, 8080, 8787, 3000, 5432]
SECRET_REGEX = re.compile(r"(sk-[a-zA-Z0-9_-]{20,}|AKIA[0-9A-Z]{16})")


def check_local_ports() -> list:
    open_ports = []
    for port in PORTS_TO_CHECK:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(0.25)
            if s.connect_ex(("127.0.0.1", port)) == 0:
                open_ports.append({"host": "127.0.0.1", "port": port, "state": "OPEN"})
    return open_ports


def check_file_permissions_and_secrets(target: Path) -> dict:
    world_writable = []
    secret_hits = []
    if not target.exists():
        return {"world_writable": world_writable, "secret_hits": secret_hits}

    for root, _, files in os.walk(target):
        for name in files:
            p = Path(root) / name
            if p == Path(__file__).resolve():
                continue
            try:
                mode = p.stat().st_mode
                if mode & stat.S_IWOTH:
                    world_writable.append(str(p))
                if p.suffix.lower() in {".py", ".sh", ".json", ".env", ".txt", ".conf"}:
                    txt = p.read_text(encoding="utf-8", errors="ignore")
                    if SECRET_REGEX.search(txt):
                        secret_hits.append({"file": str(p), "note": "POSSIVEL_CHAVE_EXPOSTA"})
            except OSError:
                continue

    return {"world_writable": world_writable, "secret_hits": secret_hits}


def main() -> None:
    BASE_DIR.mkdir(parents=True, exist_ok=True)
    perms_secrets = check_file_permissions_and_secrets(BASE_DIR)
    result = {
        "checked_at_utc": datetime.now(timezone.utc).isoformat(),
        "directory": str(BASE_DIR),
        "open_local_ports": check_local_ports(),
        "world_writable_files": perms_secrets["world_writable"],
        "possible_secrets_in_files": perms_secrets["secret_hits"]
    }
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()

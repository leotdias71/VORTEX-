#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import json
import time
from datetime import datetime
from pathlib import Path
from vortex_flask_guard import is_ip_blocked

BASE_DIR = Path(os.environ.get("PREFIX", "/data/data/com.termux/files/usr")) / "opt" / "sistema_comercial"
LOG_FILE = BASE_DIR / "access.log"
BLACKLIST_PATH = BASE_DIR / "vortex_blacklist.json"


def run_controlled_stress(test_ip: str = "198.51.100.77") -> None:
    start_t = time.time()
    BASE_DIR.mkdir(parents=True, exist_ok=True)
    if not LOG_FILE.exists():
        LOG_FILE.touch()

    ts = datetime.now().strftime("%d/%b/%Y:%H:%M:%S +0000")
    synthetic_lines = [
        f'{test_ip} - - [{ts}] "GET /zzz-nonexistent-xyz999 HTTP/1.1" 404 120\n',
        f'{test_ip} - - [{ts}] "GET /api/v1/admin/config HTTP/1.1" 403 90\n',
        f'{test_ip} - - [{ts}] "GET /api/v1/partners/export HTTP/1.1" 401 90\n',
        f'{test_ip} - - [{ts}] "GET /api/v1/keys HTTP/1.1" 403 90\n',
    ]

    with open(LOG_FILE, "a", encoding="utf-8") as f:
        for line in synthetic_lines:
            f.write(line)
            f.flush()
            time.sleep(0.25)

    # Aguarda o correlator processar a janela em até 5 segundos
    deadline = time.time() + 5.0
    blocked_confirmed = False
    while time.time() < deadline:
        if BLACKLIST_PATH.exists():
            try:
                data = json.loads(BLACKLIST_PATH.read_text(encoding="utf-8"))
                if test_ip in data.get("blocked_ips", {}):
                    blocked_confirmed = True
                    break
            except json.JSONDecodeError:
                pass
        time.sleep(0.25)

    elapsed = round(time.time() - start_t, 2)
    guard_check = is_ip_blocked(test_ip)
    print(f"TEST_IP={test_ip} | BLOCKED_IN_JSON={blocked_confirmed} | FLASK_GUARD_403={guard_check} | ELAPSED_S={elapsed}")


if __name__ == "__main__":
    run_controlled_stress()

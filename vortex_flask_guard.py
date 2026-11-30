#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import json
import time
import fcntl
from pathlib import Path
from flask import Flask, jsonify, request

BASE_DIR = Path(os.environ.get("PREFIX", "/data/data/com.termux/files/usr")) / "opt" / "sistema_comercial"
BLACKLIST_PATH = BASE_DIR / "vortex_blacklist.json"
LOCK_PATH = BASE_DIR / ".vortex_state.lock"


def is_ip_blocked(ip: str) -> bool:
    if not BLACKLIST_PATH.exists():
        return False
    now_ts = time.time()
    with open(LOCK_PATH, "w", encoding="utf-8") as lock_f:
        fcntl.flock(lock_f.fileno(), fcntl.LOCK_EX)
        try:
            try:
                data = json.loads(BLACKLIST_PATH.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                return False

            blocked = data.get("blocked_ips", {})
            entry = blocked.get(ip)
            if not entry:
                return False

            if entry.get("expires_epoch", 0) <= now_ts:
                del blocked[ip]
                BLACKLIST_PATH.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
                return False

            return True
        finally:
            fcntl.flock(lock_f.fileno(), fcntl.LOCK_UN)


def register_vortex_guard(app: Flask) -> Flask:
    @app.before_request
    def _enforce_vortex_ac():
        client_ip = request.headers.get("X-Forwarded-For", request.remote_addr or "127.0.0.1").split(",")[0].strip()
        if is_ip_blocked(client_ip):
            return jsonify({
                "status": "blocked",
                "enforcer": "VORTEX_AC_NIVEL_3",
                "ip": client_ip
            }), 403
    return app


if __name__ == "__main__":
    import sys
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
    app = Flask(f"vortex_guarded_{port}")
    register_vortex_guard(app)

    @app.route("/health")
    def health():
        return jsonify({"ok": True, "port": port}), 200

    app.run(host="127.0.0.1", port=port)

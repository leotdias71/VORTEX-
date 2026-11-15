#!/usr/bin/env python3
import subprocess, shutil, os, time
from flask import Flask, jsonify

app = Flask(__name__)

@app.route('/api/v1/crypto/audit', methods=['GET'])
def api_audit():
    script_gp = "default(timer,1); p=nextprime(2^256+random(1000000)); q=nextprime(2^256+random(1000000)); n=p*q; phi=(p-1)*(q-1); e=65537; d=Lift(Mod(e,phi)^-1); printf(\"%d|%d|%d\", bitlength(n), (e*d)%phi==1, gettime()); quit;"
    res = subprocess.run(["gp", "-q"], input=script_gp, text=True, capture_output=True)
    out = res.stdout.strip().split('|')
    return jsonify({"status": "sucesso", "bits": int(out[0]), "valido": bool(int(out[1])), "tempo_ms": int(out[2])})

@app.route('/api/v1/system/health', methods=['GET'])
def api_health():
    total, used, free = shutil.disk_usage(os.getenv("PREFIX", "/data/data/com.termux/files/usr"))
    mem_total, mem_avail = 0, 0
    try:
        with open("/proc/meminfo", "r") as f:
            for line in f:
                parts = line.split()
                if parts[0] == "MemTotal:": mem_total = int(parts[1]) // 1024
                elif parts[0] == "MemAvailable:": mem_avail = int(parts[1]) // 1024
    except Exception: pass
    return jsonify({
        "status": "online",
        "timestamp": int(time.time()),
        "ram_mb": {"total": mem_total, "disponivel": mem_avail},
        "disco_mb": {"total": round(total/1048576, 2), "livre": round(free/1048576, 2)}
    })

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=8080)

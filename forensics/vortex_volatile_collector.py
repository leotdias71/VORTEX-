import hashlib, json, os, subprocess, time

BASE = os.path.expandvars("$PREFIX/opt/sistema_comercial")
DB_PATH = os.path.join(BASE, "vortex_db.json")
EVID_DIR = os.path.join(BASE, "forensics", "evidencias")

def run_cmd(cmd):
    try:
        return subprocess.check_output(cmd, shell=True, stderr=subprocess.STDOUT, text=True, timeout=5)
    except Exception as e:
        return f"[RESTRITO_OU_ERRO] {e}\n"

def collect_volatile():
    os.makedirs(EVID_DIR, exist_ok=True)
    ts = time.strftime("%Y%m%d_%H%M%S", time.gmtime())
    iso = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    out_path = os.path.join(EVID_DIR, f"volatile_{ts}.txt")

    sections = [
        ("1_NETWORK_SOCKETS", "ss -tunap 2>/dev/null || netstat -tunap 2>/dev/null || cat /proc/net/tcp 2>/dev/null"),
        ("2_ARP_NEIGHBORS", "ip neigh 2>/dev/null || cat /proc/net/arp 2>/dev/null"),
        ("3_ROUTING_TABLE", "ip route 2>/dev/null || cat /proc/net/route 2>/dev/null"),
        ("4_PROCESSES", "ps -ef 2>/dev/null || ps -A 2>/dev/null")
    ]
    buf = [f"=== VORTEX RFC 3227 SNAPSHOT ({iso}) ===\n"]
    for title, cmd in sections:
        buf.append(f"\n[{title}]\n{run_cmd(cmd)}")

    raw = "".join(buf).encode("utf-8", errors="replace")
    with open(out_path, "wb") as f:
        f.write(raw)

    digest = hashlib.sha256(raw).hexdigest()
    with open(DB_PATH, "r+", encoding="utf-8") as f:
        db = json.load(f)
        fs = db.setdefault("forensic_state", {"chain_of_custody": [], "heisenberg_log": []})
        fs["chain_of_custody"].append({
            "artifact": os.path.basename(out_path),
            "sha256": digest,
            "role": "First_Responder_RFC3227",
            "magic_hits": [],
            "timestamp": iso
        })
        fs["heisenberg_log"].append({"action": "volatile_snapshot_rfc3227", "target": out_path, "timestamp": iso})
        f.seek(0)
        json.dump(db, f, indent=2, ensure_ascii=False)
        f.truncate()
    print(f"COLETA_OK: {out_path}\nSHA256: {digest}")

if __name__ == "__main__":
    collect_volatile()

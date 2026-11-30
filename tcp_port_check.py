import json
import os
import socket
import sys
import time

BASE_DIR = os.path.join(
    os.environ.get("PREFIX", "/data/data/com.termux/files/usr"),
    "opt",
    "sistema_comercial",
)
OUT_FILE = os.path.join(BASE_DIR, "tcp_check_result.json")
DEFAULT_PORTS = [21, 22, 25, 53, 80, 110, 143, 443, 3306, 5432, 8080, 8443]


def check_port(host: str, port: int, timeout: float = 1.5) -> dict:
    start = time.monotonic()
    status = "closed"
    banner = ""
    try:
        with socket.create_connection((host, port), timeout=timeout) as sock:
            status = "open"
            sock.settimeout(0.8)
            try:
                data = sock.recv(128)
                if data:
                    banner = data.decode("utf-8", errors="replace").strip()
            except OSError:
                pass
    except socket.timeout:
        status = "filtered_or_timeout"
    except OSError:
        status = "closed"

    elapsed_ms = round((time.monotonic() - start) * 1000, 2)
    return {
        "port": port,
        "status": status,
        "latency_ms": elapsed_ms,
        "banner": banner,
    }


def main() -> None:
    if len(sys.argv) < 2:
        print("Uso: python tcp_port_check.py <alvo> [porta1,porta2,...]")
        sys.exit(1)

    target = sys.argv[1].strip()
    if len(sys.argv) >= 3 and sys.argv[2].strip():
        ports = [int(p.strip()) for p in sys.argv[2].split(",") if p.strip().isdigit()]
    else:
        ports = DEFAULT_PORTS

    try:
        resolved_ip = socket.gethostbyname(target)
    except socket.gaierror as exc:
        print(f"Falha ao resolver '{target}': {exc}")
        sys.exit(1)

    results = [check_port(resolved_ip, port) for port in ports]
    payload = {
        "target": target,
        "resolved_ip": resolved_ip,
        "results": results,
    }

    os.makedirs(BASE_DIR, exist_ok=True)
    with open(OUT_FILE, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2, ensure_ascii=False)

    for item in results:
        print(f"Porta {item['port']}/tcp -> {item['status']} ({item['latency_ms']} ms)")
    print(f"Salvo em: {OUT_FILE}")


if __name__ == "__main__":
    main()

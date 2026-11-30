import datetime
import json
import os
import sys
import urllib.error
import urllib.request

BASE_DIR = os.path.join(
    os.environ.get("PREFIX", "/data/data/com.termux/files/usr"),
    "opt",
    "sistema_comercial",
)
OUT_FILE = os.path.join(BASE_DIR, "http_headers_audit.json")

RECOMMENDED_HEADERS = [
    "strict-transport-security",
    "content-security-policy",
    "x-content-type-options",
    "x-frame-options",
    "referrer-policy",
    "permissions-policy",
]

EXPOSURE_HEADERS = [
    "server",
    "x-powered-by",
    "x-aspnet-version",
]


def audit_target(url: str, timeout: float = 5.0) -> dict:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Vortex-Header-Audit/1.0"},
        method="GET",
    )
    status = None
    raw_headers = {}
    error = ""

    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            status = resp.status
            raw_headers = {k.lower(): v for k, v in resp.headers.items()}
    except urllib.error.HTTPError as err:
        status = err.code
        if err.headers:
            raw_headers = {k.lower(): v for k, v in err.headers.items()}
        error = f"HTTP {err.code}"
    except Exception as exc:
        error = str(exc)

    missing = [h for h in RECOMMENDED_HEADERS if h not in raw_headers]
    present_recommended = {h: raw_headers[h] for h in RECOMMENDED_HEADERS if h in raw_headers}
    exposed_info = {h: raw_headers[h] for h in EXPOSURE_HEADERS if h in raw_headers}

    # Pontuacao simples de postura (0 a 100): perde 15 pts por header ausente e 5 pts por banner exposto
    penalty = (len(missing) * 15) + (len(exposed_info) * 5)
    posture_score = max(0, 100 - penalty)

    return {
        "timestamp": datetime.datetime.now().isoformat(),
        "url": url,
        "http_status": status,
        "posture_score_0_100": posture_score,
        "missing_security_headers": missing,
        "present_security_headers": present_recommended,
        "information_exposure_headers": exposed_info,
        "error": error,
    }


def main() -> None:
    if len(sys.argv) < 2:
        print("Uso: python http_headers_audit.py <url_autorizada> [url2 ...]")
        sys.exit(1)

    urls = [u.strip() for u in sys.argv[1:] if u.strip()]
    reports = [audit_target(u) for u in urls]

    os.makedirs(BASE_DIR, exist_ok=True)
    with open(OUT_FILE, "w", encoding="utf-8") as fh:
        json.dump({"audits": reports}, fh, indent=2, ensure_ascii=False)

    for item in reports:
        print(
            f"URL: {item['url']} | Status: {item['http_status']} | "
            f"Postura: {item['posture_score_0_100']}/100 | "
            f"Ausentes: {len(item['missing_security_headers'])}"
        )
    print(f"Relatorio salvo em: {OUT_FILE}")


if __name__ == "__main__":
    main()

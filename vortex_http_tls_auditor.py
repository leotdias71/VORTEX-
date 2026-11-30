import json, os, ssl, urllib.error, urllib.request
from datetime import datetime, timezone
from pathlib import Path

base = Path(os.environ.get("PREFIX", "/data/data/com.termux/files/usr")) / "opt" / "sistema_comercial"
base.mkdir(parents=True, exist_ok=True)
db_path = base / "vortex_db.json"

alvos_autorizados = ["https://example.com"]
cabecalhos_recomendados = ["strict-transport-security", "content-security-policy", "x-content-type-options", "x-frame-options"]

resultados = []
ctx = ssl.create_default_context()

for url in alvos_autorizados:
    item = {
        "url": url,
        "usa_https": url.lower().startswith("https://"),
        "acessivel": False,
        "status_http": None,
        "cabecalhos_ausentes": [],
        "tls_versao_negociada": None,
    }
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Vortex-AVS-Auditor/4.1"})
        with urllib.request.urlopen(req, timeout=8, context=ctx) as resp:
            item["acessivel"] = True
            item["status_http"] = resp.status
            headers_lower = {k.lower(): v for k, v in resp.headers.items()}
            item["cabecalhos_ausentes"] = [h for h in cabecalhos_recomendados if h not in headers_lower]
            if resp.fp and getattr(resp.fp, "raw", None) and getattr(resp.fp.raw, "_sock", None):
                sock = resp.fp.raw._sock
                if hasattr(sock, "version"):
                    item["tls_versao_negociada"] = sock.version()
    except urllib.error.HTTPError as err:
        item["acessivel"] = True
        item["status_http"] = err.code
        headers_lower = {k.lower(): v for k, v in (err.headers.items() if err.headers else [])}
        item["cabecalhos_ausentes"] = [h for h in cabecalhos_recomendados if h not in headers_lower]
    except Exception as exc:
        item["erro_conexao"] = type(exc).__name__
    resultados.append(item)

db = json.loads(db_path.read_text(encoding="utf-8")) if db_path.exists() else {}
db["http_tls_audit_avs"] = {
    "utc": datetime.now(timezone.utc).isoformat(),
    "arquitetura": "Vortex v4.1",
    "agentes": ["AVS", "APDVE"],
    "repositorio": "leotdias71/VORTEX-",
    "alvos_auditados": resultados,
    "segredo_em_disco": False,
    "status": "HTTP_TLS_AUDIT_AVS_OK",
}
db_path.write_text(json.dumps(db, indent=2, ensure_ascii=False), encoding="utf-8")
print("HTTP_TLS_AUDIT_AVS_OK | alvos:", len(resultados))

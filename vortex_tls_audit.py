import datetime
import re
import socket
import ssl
import urllib.request


def check_tls_days_remaining(hostname: str, timeout: float = 5.0) -> int | None:
    ctx = ssl.create_default_context()
    try:
        with socket.create_connection((hostname, 443), timeout=timeout) as sock:
            with ctx.wrap_socket(sock, server_hostname=hostname) as ssock:
                cert = ssock.getpeercert()
                if not cert:
                    return None
                not_after = cert.get("notAfter")
                if not not_after:
                    return None
                exp = datetime.datetime.strptime(not_after, "%b %d %H:%M:%S %Y %Z").replace(
                    tzinfo=datetime.timezone.utc
                )
                return (exp - datetime.datetime.now(datetime.timezone.utc)).days
    except Exception:
        return None


def audit_website(url: str, timeout: float = 8.0) -> dict:
    normalized_url = url if url.startswith(("http://", "https://")) else f"https://{url}"
    hostname = re.sub(r"^https?://", "", normalized_url).split("/")[0].split(":")[0]
    findings = []

    tls_days = check_tls_days_remaining(hostname, timeout=timeout)
    if tls_days is None:
        findings.append("Falha ou ausencia de certificado HTTPS/TLS valido na porta 443.")
    elif tls_days < 15:
        findings.append(f"Certificado SSL proximo do vencimento ({tls_days} dias restantes).")

    req = urllib.request.Request(
        normalized_url,
        headers={"User-Agent": "VortexAuditor/4.1"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            status_code = resp.getcode()
    except Exception as exc:
        status_code = None
        findings.append(f"Falha na requisicao HTTP/HTTPS: {exc}")

    return {
        "target": normalized_url,
        "hostname": hostname,
        "tls_days_remaining": tls_days,
        "http_status": status_code,
        "findings": findings,
    }


if __name__ == "__main__":
    print("Modulo carregado em $PREFIX/opt/sistema_comercial/vortex_tls_audit.py")

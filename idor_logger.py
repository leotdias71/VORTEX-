import datetime
import json
import os
import urllib.error
import urllib.request

BASE_DIR = os.path.join(
    os.environ.get("PREFIX", "/data/data/com.termux/files/usr"),
    "opt",
    "sistema_comercial",
)
LOG_FILE = os.path.join(BASE_DIR, "access_control_tests.json")


def run_test(
    test_id: str,
    actor: str,
    method: str,
    url: str,
    headers: dict,
    body: str | None = None,
    expected_blocked: bool = True,
) -> dict:
    data = body.encode("utf-8") if body is not None else None
    req = urllib.request.Request(url, data=data, headers=headers, method=method.upper())
    status = None
    snippet = ""
    error = ""

    try:
        with urllib.request.urlopen(req, timeout=5.0) as resp:
            status = resp.status
            snippet = resp.read(200).decode("utf-8", errors="replace")
    except urllib.error.HTTPError as err:
        status = err.code
        snippet = (err.read(200).decode("utf-8", errors="replace") if err.fp else "")
    except Exception as exc:
        error = str(exc)

    blocked = status in (401, 403, 404) if status is not None else False
    potential_issue = (blocked != expected_blocked) if error == "" else False

    return {
        "timestamp": datetime.datetime.now().isoformat(),
        "test_id": test_id,
        "actor": actor,
        "method": method.upper(),
        "url": url,
        "status": status,
        "blocked": blocked,
        "expected_blocked": expected_blocked,
        "potential_access_flaw": potential_issue,
        "response_snippet": snippet,
        "error": error,
    }


def main() -> None:
    # Exemplo configuravel via variaveis de ambiente para alvo autorizado
    url = os.environ.get("TEST_URL", "").strip()
    if not url:
        print("Defina TEST_URL='http://127.0.0.1:8080/recurso/1' (alvo autorizado).")
        return

    method = os.environ.get("TEST_METHOD", "GET").strip()
    actor = os.environ.get("TEST_ACTOR", "session_a_on_obj_b").strip()
    auth = os.environ.get("TEST_AUTH", "").strip()
    payload_body = os.environ.get("TEST_BODY")

    headers = {"User-Agent": "Vortex-AC-Audit/1.0"}
    if auth:
        headers["Authorization"] = auth
    if payload_body is not None:
        headers.setdefault("Content-Type", "application/json")

    record = run_test("TC-01", actor, method, url, headers, payload_body, expected_blocked=True)
    os.makedirs(BASE_DIR, exist_ok=True)

    existing = []
    if os.path.exists(LOG_FILE):
        try:
            with open(LOG_FILE, "r", encoding="utf-8") as fh:
                existing = json.load(fh)
                if not isinstance(existing, list):
                    existing = []
        except Exception:
            existing = []

    existing.append(record)
    with open(LOG_FILE, "w", encoding="utf-8") as fh:
        json.dump(existing, fh, indent=2, ensure_ascii=False)

    print(json.dumps(record, indent=2, ensure_ascii=False))
    print(f"Registro salvo em: {LOG_FILE}")


if __name__ == "__main__":
    main()

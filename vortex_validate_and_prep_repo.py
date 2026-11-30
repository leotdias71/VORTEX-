import datetime
import hashlib
import json
import os

BASE_DIR = os.path.join(
    os.environ.get("PREFIX", "/data/data/com.termux/files/usr"),
    "opt",
    "sistema_comercial",
)
HTML_FILE = os.path.join(BASE_DIR, "vortex_executive_report.html")
DB_FILE = os.path.join(BASE_DIR, "vortex_db.json")
OUT_PREP = os.path.join(BASE_DIR, "vortex_repo_sync_prep.json")

ARTIFACTS = [
    "http_headers_audit.py",
    "run_headers_from_file.py",
    "proto_audit_probe.py",
    "vortex_integrate_all.py",
    "vortex_manifest_builder.py",
    "vortex_strict_auth_guard.py",
    "vortex_export_bundle.py",
    "run_vortex_pipeline.sh",
    "vortex_commercial_brief.md",
    "vortex_executive_report.html",
]


def file_sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def validate_html(path: str) -> dict:
    if not os.path.exists(path):
        return {"exists": False, "valid_structure": False, "size_bytes": 0}
    size = os.path.getsize(path)
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        content = fh.read()
    has_doctype = "<!DOCTYPE html>" in content or "<html" in content.lower()
    has_closing = "</html>" in content.lower()
    has_title = "Vortex" in content
    return {
        "exists": True,
        "valid_structure": bool(size > 0 and has_doctype and has_closing and has_title),
        "size_bytes": size,
    }


def main() -> None:
    os.makedirs(BASE_DIR, exist_ok=True)
    now_iso = datetime.datetime.now().isoformat()

    html_status = validate_html(HTML_FILE)
    artifact_inventory = []
    for name in ARTIFACTS:
        fpath = os.path.join(BASE_DIR, name)
        exists = os.path.exists(fpath)
        artifact_inventory.append({
            "file": name,
            "path": fpath,
            "exists": exists,
            "size_bytes": os.path.getsize(fpath) if exists else 0,
            "sha256": file_sha256(fpath) if exists else None,
        })

    prep = {
        "generated_at": now_iso,
        "ecosystem": "V",
        "repository_target": "leotdias71/VORTEX-",
        "persistence_path": BASE_DIR,
        "html_validation": html_status,
        "artifacts": artifact_inventory,
        "recommended_git_commands": [
            "git status",
            "git add *.py *.sh *.md *.html",
            'git commit -m "feat(v): pipeline, auth guard, risk weights e html report"',
            "git push origin HEAD",
        ],
    }

    with open(OUT_PREP, "w", encoding="utf-8") as fh:
        json.dump(prep, fh, indent=2, ensure_ascii=False)

    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, "r", encoding="utf-8") as fh:
                db = json.load(fh)
            if isinstance(db, dict):
                db["html_validation"] = html_status
                db["repo_sync_prep"] = {
                    "updated_at": now_iso,
                    "repository_target": "leotdias71/VORTEX-",
                    "prep_file": OUT_PREP,
                }
                with open(DB_FILE, "w", encoding="utf-8") as fh:
                    json.dump(db, fh, indent=2, ensure_ascii=False)
        except Exception:
            pass

    print(f"HTML valido: {html_status['valid_structure']} ({html_status['size_bytes']} bytes)")
    print(f"Preparacao de sincronizacao salva em: {OUT_PREP}")


if __name__ == "__main__":
    main()

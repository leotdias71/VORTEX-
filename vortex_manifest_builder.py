import datetime
import hashlib
import json
import os

BASE_DIR = os.path.join(
    os.environ.get("PREFIX", "/data/data/com.termux/files/usr"),
    "opt",
    "sistema_comercial",
)
HOME_DIR = os.path.expanduser("~")
OUT_MANIFEST = os.path.join(BASE_DIR, "vortex_manifest.json")
DB_FILE = os.path.join(BASE_DIR, "vortex_db.json")

MAX_HASH_BYTES = 5 * 1024 * 1024  # Ignora hash de arquivos maiores que 5 MB para preservar RAM no celular


def sha256_file(path: str) -> str:
    try:
        if os.path.getsize(path) > MAX_HASH_BYTES:
            return "skipped_large_file"
        h = hashlib.sha256()
        with open(path, "rb") as fh:
            for chunk in iter(lambda: fh.read(65536), b""):
                h.update(chunk)
        return h.hexdigest()
    except OSError:
        return "unreadable"


def scan_dir_shallow(root_path: str, max_depth: int = 2) -> list[dict]:
    records = []
    if not os.path.isdir(root_path):
        return records

    root_depth = root_path.rstrip(os.sep).count(os.sep)
    for current_root, dirs, files in os.walk(root_path):
        current_depth = current_root.rstrip(os.sep).count(os.sep) - root_depth
        if current_depth >= max_depth:
            dirs[:] = []

        for fname in sorted(files):
            fpath = os.path.join(current_root, fname)
            try:
                st = os.stat(fpath)
                records.append({
                    "path": fpath,
                    "name": fname,
                    "size_bytes": st.st_size,
                    "modified_at": datetime.datetime.fromtimestamp(st.st_mtime).isoformat(),
                    "sha256": sha256_file(fpath),
                })
            except OSError:
                continue
    return records


def build_manifest() -> None:
    os.makedirs(BASE_DIR, exist_ok=True)
    now_iso = datetime.datetime.now().isoformat()

    sistema_files = scan_dir_shallow(BASE_DIR, max_depth=3)
    home_files = scan_dir_shallow(HOME_DIR, max_depth=2)

    manifest = {
        "generated_at": now_iso,
        "environment": "TERMUX",
        "persistence_path": BASE_DIR,
        "home_path": HOME_DIR,
        "counts": {
            "sistema_comercial_files": len(sistema_files),
            "home_shallow_files": len(home_files),
        },
        "sistema_comercial_artifacts": sistema_files,
        "home_shallow_artifacts": home_files,
    }

    with open(OUT_MANIFEST, "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=2, ensure_ascii=False)

    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, "r", encoding="utf-8") as fh:
                db = json.load(fh)
            if isinstance(db, dict):
                db["manifest_summary"] = {
                    "updated_at": now_iso,
                    "manifest_file": OUT_MANIFEST,
                    "sistema_comercial_files": len(sistema_files),
                    "home_shallow_files": len(home_files),
                }
                with open(DB_FILE, "w", encoding="utf-8") as fh:
                    json.dump(db, fh, indent=2, ensure_ascii=False)
        except Exception:
            pass

    print(f"Manifesto salvo em: {OUT_MANIFEST}")
    print(f"Arquivos em sistema_comercial: {len(sistema_files)} | HOME (2 niveis): {len(home_files)}")


if __name__ == "__main__":
    build_manifest()

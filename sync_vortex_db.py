import datetime
import json
import os

BASE_DIR = os.path.join(
    os.environ.get("PREFIX", "/data/data/com.termux/files/usr"),
    "opt",
    "sistema_comercial",
)
TESTS_FILE = os.path.join(BASE_DIR, "access_control_tests.json")
DB_FILE = os.path.join(BASE_DIR, "vortex_db.json")


def load_json(path: str, default):
    if not os.path.exists(path):
        return default
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def consolidate() -> None:
    os.makedirs(BASE_DIR, exist_ok=True)
    tests_data = load_json(TESTS_FILE, [])
    if not isinstance(tests_data, list):
        tests_data = []

    db_data = load_json(DB_FILE, {})
    if not isinstance(db_data, dict):
        db_data = {}

    existing_entries = db_data.get("access_control_tests", [])
    if not isinstance(existing_entries, list):
        existing_entries = []

    seen = {
        (
            item.get("timestamp"),
            item.get("test_id"),
            item.get("actor"),
            item.get("method"),
            item.get("url"),
            item.get("status"),
        )
        for item in existing_entries
        if isinstance(item, dict)
    }

    added = 0
    for entry in tests_data:
        if not isinstance(entry, dict):
            continue
        sig = (
            entry.get("timestamp"),
            entry.get("test_id"),
            entry.get("actor"),
            entry.get("method"),
            entry.get("url"),
            entry.get("status"),
        )
        if sig not in seen:
            existing_entries.append(entry)
            seen.add(sig)
            added += 1

    potential_flaws = [
        e for e in existing_entries if e.get("potential_access_flaw") is True
    ]

    db_data["system"] = db_data.get("system", "Vortex")
    db_data["persistence_path"] = BASE_DIR
    db_data["last_sync"] = datetime.datetime.now().isoformat()
    db_data["access_control_tests"] = existing_entries
    db_data["audit_summary"] = {
        "total_access_tests": len(existing_entries),
        "new_entries_added": added,
        "potential_access_flaws": len(potential_flaws),
    }

    with open(DB_FILE, "w", encoding="utf-8") as fh:
        json.dump(db_data, fh, indent=2, ensure_ascii=False)

    print(
        f"Consolidado em {DB_FILE}: +{added} novos | "
        f"total={len(existing_entries)} | "
        f"indicios={len(potential_flaws)}"
    )


if __name__ == "__main__":
    consolidate()

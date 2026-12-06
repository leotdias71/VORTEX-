import hashlib, json, os, time

MAGIC_HEADERS = {
    b"\x4d\x5a": "PE_EXE_MZ",
    b"\x25\x50\x44\x46": "PDF_DOC",
    b"\x89\x50\x4e\x47": "PNG_IMG",
    b"\x50\x4b\x03\x04": "ZIP_ARCHIVE"
}

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

def scan_magic_numbers(path):
    hits = []
    with open(path, "rb") as f:
        blob = f.read(1048576)
        for sig, label in MAGIC_HEADERS.items():
            idx = blob.find(sig)
            if idx != -1:
                hits.append({"type": label, "offset": idx})
    return hits

def register_custody(db_path, artifact_path, role="First_Responder"):
    digest = sha256_file(artifact_path)
    carved = scan_magic_numbers(artifact_path)
    with open(db_path, "r+", encoding="utf-8") as f:
        db = json.load(f)
        ts = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        db["forensic_state"]["chain_of_custody"].append({
            "artifact": os.path.basename(artifact_path),
            "sha256": digest,
            "role": role,
            "magic_hits": carved,
            "timestamp": ts
        })
        db["forensic_state"]["heisenberg_log"].append({
            "action": "read_hash_carve",
            "target": artifact_path,
            "timestamp": ts
        })
        f.seek(0)
        json.dump(db, f, indent=2, ensure_ascii=False)
        f.truncate()
    return digest, carved

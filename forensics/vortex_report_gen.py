import hashlib, json, os, time

BASE = os.path.expandvars("$PREFIX/opt/sistema_comercial")
DB_PATH = os.path.join(BASE, "vortex_db.json")
OUT_DIR = os.path.join(BASE, "forensics", "laudos")

def build_timeline(fs):
    ev = []
    for c in fs.get("chain_of_custody", []):
        sha = c.get("sha256", "")[:12]
        ev.append((c.get("timestamp", ""), "CUSTODIA", f"{c.get('artifact')} ({c.get('role')}) SHA256={sha}..."))
    for i in fs.get("intent_analyses", []):
        ev.append((i.get("timestamp", ""), "INTENCAO", f"{i.get('file')} -> {i.get('verdict')}"))
    for h in fs.get("heisenberg_log", []):
        ev.append((h.get("timestamp", ""), "HEISENBERG", f"{h.get('action')} -> {os.path.basename(h.get('target', ''))}"))
    return sorted(ev, key=lambda x: x[0])

def generate_report(db_path=DB_PATH, out_dir=OUT_DIR):
    os.makedirs(out_dir, exist_ok=True)
    with open(db_path, "r", encoding="utf-8") as f:
        fs = json.load(f).get("forensic_state", {})
    ts_id = time.strftime("%Y%m%d_%H%M%S", time.gmtime())
    out_file = os.path.join(out_dir, f"laudo_vortex_{ts_id}.md")
    lines = [
        f"# Laudo Pericial e Auditoria Vortex ({ts_id} UTC)",
        f"- **Versão:** `{fs.get('version', '4.1-forensic')}`",
        f"- **Ordem de Volatilidade (RFC 3227):** {', '.join(fs.get('volatility_order', []))}",
        "", "## 1. Cadeia de Custódia",
        "| Timestamp | Artefato | Papel | SHA-256 | Magic Hits |",
        "| :--- | :--- | :--- | :--- | :--- |"
    ]
    for c in fs.get("chain_of_custody", []):
        hits = ", ".join(f"{m['type']}@{m['offset']}" for m in c.get("magic_hits", [])) or "Nenhum"
        lines.append(f"| {c.get('timestamp')} | {c.get('artifact')} | {c.get('role')} | `{c.get('sha256')}` | {hits} |")
    lines += ["", "## 2. Análise Estática de Intenção", "| Timestamp | Arquivo | Veredito | SHA-256 | Indicadores |", "| :--- | :--- | :--- | :--- | :--- |"]
    for i in fs.get("intent_analyses", []):
        ind = "; ".join(f"{k}: {len(v)}" for k, v in i.get("hits", {}).items()) or "Nenhum"
        lines.append(f"| {i.get('timestamp')} | {i.get('file')} | **{i.get('verdict')}** | `{i.get('sha256','')[:16]}...` | {ind} |")
    lines += ["", "## 3. Timeline Unificada", "| Timestamp (UTC) | Tipo | Evento |", "| :--- | :--- | :--- |"]
    for t, kind, desc in build_timeline(fs):
        lines.append(f"| {t} | {kind} | {desc} |")
    content = "\n".join(lines) + "\n"
    with open(out_file, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"LAUDO_GERADO: {out_file}\nSHA256_LAUDO: {hashlib.sha256(content.encode('utf-8')).hexdigest()}")
    return out_file

if __name__ == "__main__":
    generate_report()

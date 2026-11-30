import datetime
import html
import json
import os

BASE_DIR = os.path.join(
    os.environ.get("PREFIX", "/data/data/com.termux/files/usr"),
    "opt",
    "sistema_comercial",
)
DB_FILE = os.path.join(BASE_DIR, "vortex_db.json")
BRIEF_MD = os.path.join(BASE_DIR, "vortex_commercial_brief.md")
OUT_HTML = os.path.join(BASE_DIR, "vortex_executive_report.html")


def read_json_safe(path: str) -> dict:
    if not os.path.exists(path):
        return {}
    try:
        with open(path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def read_text_safe(path: str) -> str:
    if not os.path.exists(path):
        return "Resumo comercial ainda nao gerado."
    try:
        with open(path, "r", encoding="utf-8") as fh:
            return fh.read()
    except Exception:
        return "Falha ao ler resumo comercial."


def build_html() -> None:
    os.makedirs(BASE_DIR, exist_ok=True)
    now_iso = datetime.datetime.now().isoformat()
    db = read_json_safe(DB_FILE)
    brief_txt = read_text_safe(BRIEF_MD)
    summary = db.get("audit_summary", {}) if isinstance(db.get("audit_summary"), dict) else {}

    score = html.escape(str(summary.get("computed_risk_score_0_100", 0)))
    tier = html.escape(str(summary.get("computed_risk_tier", "BAIXO")))
    flaws = html.escape(str(summary.get("potential_access_flaws", 0)))
    protos = html.escape(str(summary.get("reachable_protocol_findings", 0)))
    manifest_files = html.escape(
        str(db.get("manifest_summary", {}).get("sistema_comercial_files", 0))
    )

    page = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Vortex — Relatorio Tecnico-Executivo</title>
<style>
  body {{ font-family: sans-serif; margin: 16px; background: #0f172a; color: #e2e8f0; }}
  .card {{ background: #1e293b; border-radius: 8px; padding: 14px; margin-bottom: 12px; }}
  .grid {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 8px; }}
  .kpi {{ background: #0f172a; padding: 10px; border-radius: 6px; }}
  .val {{ font-size: 1.25rem; font-weight: bold; color: #38bdf8; }}
  pre {{ white-space: pre-wrap; word-break: break-word; background: #0f172a; padding: 12px; border-radius: 6px; }}
</style>
</head>
<body>
  <div class="card">
    <h2>Vortex — Pacote de Auditoria e Governanca</h2>
    <p><strong>Gerado em:</strong> {html.escape(now_iso)} | <strong>Diretorio:</strong> {html.escape(BASE_DIR)}</p>
    <div class="grid">
      <div class="kpi"><div>Score de Risco</div><div class="val">{score} / 100 ({tier})</div></div>
      <div class="kpi"><div>Falhas de Acesso</div><div class="val">{flaws}</div></div>
      <div class="kpi"><div>Protocolos Ativos</div><div class="val">{protos}</div></div>
      <div class="kpi"><div>Artefatos no Modulo</div><div class="val">{manifest_files}</div></div>
    </div>
  </div>
  <div class="card">
    <h3>Resumo Consolidado (vortex_commercial_brief.md)</h3>
    <pre>{html.escape(brief_txt)}</pre>
  </div>
</body>
</html>
"""
    with open(OUT_HTML, "w", encoding="utf-8") as fh:
        fh.write(page)
    print(f"Relatorio HTML gerado em: {OUT_HTML}")


if __name__ == "__main__":
    build_html()

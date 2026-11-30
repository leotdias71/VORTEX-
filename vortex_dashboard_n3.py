import os
import json
import html
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs
from iara_neural_core import IaraNeuralCore
from vortex_neuromodulator_n5 import VortexNeuromodulatorN5

BASE_DIR = os.path.expandvars("$PREFIX/opt/sistema_comercial")
JSON_PATH = os.path.join(BASE_DIR, "vortex_db.json")
HOST = "127.0.0.1"
PORT = 8080

class VortexDashboardHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        # Silencia logs verbosos no stdout para manter terminal limpo
        pass

    def do_GET(self):
        parsed = urlparse(self.path)
        params = parse_qs(parsed.query)

        core = IaraNeuralCore()
        amae = VortexNeuromodulatorN5()

        action_msg = ""
        if params.get("action") == ["sleep"]:
            core.consolidate_sleep_cycle()
            action_msg = "Ciclo de sono sinaptico executado (conexoes fracas podadas)."

        # Atualiza telemetria viva N0 -> N5 antes de renderizar
        amae.modulate()

        state = {}
        if os.path.exists(JSON_PATH):
            with open(JSON_PATH, "r", encoding="utf-8") as f:
                state = json.load(f)

        n0 = state.get("level_0_autonomic", {})
        n5 = state.get("level_5_neuromodulation", {})
        routing = state.get("neural_routing", [])
        audit = state.get("last_surface_audit_n1", {})

        rows_html = ""
        for r in routing:
            badge = "<span style='color:#00ff88;font-weight:bold;'>ATIVA</span>" if r.get("active") else "<span style='color:#ff5555;'>INIBIDA</span>"
            rows_html += (
                f"<tr>"
                f"<td>{html.escape(str(r.get('source')))} &rarr; {html.escape(str(r.get('target')))}</td>"
                f"<td><b>{r.get('weight')}</b></td>"
                f"<td>Tier {r.get('priority_tier')}</td>"
                f"<td>{badge}</td>"
                f"</tr>"
            )

        audit_html = "<p style='color:#888;'>Nenhuma auditoria N1 executada ainda. Use: <code>vortex audit exemplo.com</code></p>"
        if audit:
            missing = ", ".join(audit.get("missing_security_headers", [])) or "Nenhum"
            audit_html = f"""
            <ul>
                <li><b>Alvo:</b> {html.escape(str(audit.get('target')))} (Porta {audit.get('port')})</li>
                <li><b>Protocolo TLS:</b> {html.escape(str(audit.get('tls_version')))} | <b>Expira:</b> {html.escape(str(audit.get('cert_not_after')))}</li>
                <li><b>Status HTTP:</b> {audit.get('http_status')} | <b>Banner Server:</b> {html.escape(str(audit.get('server_banner_exposed')))}</li>
                <li><b>Headers Ausentes:</b> <span style='color:#ffaa00;'>{html.escape(missing)}</span></li>
            </ul>
            """

        banner = f"<div style='background:#004422;padding:8px;border-left:4px solid #00ff88;margin-bottom:12px;'>{action_msg}</div>" if action_msg else ""

        page = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="refresh" content="10">
<title>VORTEX v4.2 — Painel N3</title>
<style>
  body {{ background:#0d1117; color:#c9d1d9; font-family:monospace; padding:12px; margin:0; }}
  h2 {{ color:#00ff88; border-bottom:1px solid #30363d; padding-bottom:4px; font-size:16px; }}
  .card {{ background:#161b22; border:1px solid #30363d; border-radius:6px; padding:10px; margin-bottom:12px; }}
  table {{ width:100%; border-collapse:collapse; font-size:12px; }}
  th, td {{ border-bottom:1px solid #21262d; padding:6px; text-align:left; }}
  th {{ color:#58a6ff; }}
  .btn {{ display:inline-block; background:#238636; color:#fff; padding:6px 12px; text-decoration:none; border-radius:4px; font-size:12px; }}
</style>
</head>
<body>
  <h2>VORTEX v4.2 — TELEMETRIA LOCAL (127.0.0.1:8080)</h2>
  {banner}
  <div class="card">
    <b>[N0 + N5] HOMEOSTASE E NEUROMODULACAO</b><br><br>
    Status N0: <b>{n0.get('status', 'N/A')}</b> | RAM: <b>{n0.get('ram_used_pct', 0)}%</b> ({n0.get('ram_available_mb', 0)} MB livres)<br>
    Disco Livre: <b>{n0.get('disk_free_mb', 0)} MB</b> | CPU Load (1m): <b>{n0.get('cpu_load_1m', 0)}</b><br>
    Regime N5: <b>{n5.get('regime', 'N/A')}</b> | Limiar (&theta;): <b>{n5.get('threshold', 0)}</b> | Decaimento (&gamma;): <b>{n5.get('decay', 0)}</b><br><br>
    <a class="btn" href="/?action=sleep">Executar Poda Sinaptica (Sleep)</a>
    <a class="btn" style="background:#1f6feb;" href="/">Atualizar Agora</a>
  </div>
  <div class="card">
    <b>[N1 &harr; N4] MATRIZ DE ROTEAMENTO SINAPTICO</b><br><br>
    <table>
      <tr><th>Aresta</th><th>Peso</th><th>Prioridade</th><th>Estado</th></tr>
      {rows_html}
    </table>
  </div>
  <div class="card">
    <b>[N1 - ARA] ULTIMA AUDITORIA DEFENSIVA DE SUPERFICIE</b>
    {audit_hmkdir -p $PREFIX/opt/sistema_comercial

# ==============================================================================
# MÓDULO 1: Agente Corpo Caloso - Fusão Inter-Janelas e Vetores (Nível 4)
# ==============================================================================
cat << 'EOF' > $PREFIX/opt/sistema_comercial/vortex_corpus_callosum_n4.py
import os
import sys
import json
import time
from iara_neural_core import IaraNeuralCore
from vortex_neuromodulator_n5 import VortexNeuromodulatorN5

BASE_DIR = os.path.expandvars("$PREFIX/opt/sistema_comercial")
JSON_PATH = os.path.join(BASE_DIR, "vortex_db.json")
VECTORS_PATH = os.path.join(BASE_DIR, "vortex_vectors.json")

class VortexCorpusCallosumN4:
    def __init__(self):
        self.core = IaraNeuralCore()
        self.amae_n5 = VortexNeuromodulatorN5()

    def _load_vectors(self):
        if os.path.exists(VECTORS_PATH):
            try:
                with open(VECTORS_PATH, "r", encoding="utf-8") as f:
                    return json.load(f)
            except (json.JSONDecodeError, OSError):
                return {"vectors": []}
        return {"vectors": []}

    def _save_vectors(self, data):
        tmp = VECTORS_PATH + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        os.replace(tmp, VECTORS_PATH)

    def add_vector(self, name: str, objective: str):
        data = self._load_vectors()
        vec_id = f"VEC_{len(data['vectors']) + 1:03d}"
        ativo, peso = self.core.fire_event("GEMINI_ACC_N4", f"VECTOR_{vec_id}", 1)

        entry = {
            "id": vec_id,
            "name": name,
            "objective": objective,
            "synaptic_weight": peso,
            "active": ativo,
            "created_at": round(time.time(), 2)
        }
        data["vectors"].append(entry)
        self._save_vectors(data)
        self.merge_into_bus()
        return entry

    def merge_into_bus(self):
        """Funde todos os vetores e abas no barramento central vortex_db.json."""
        self.amae_n5.modulate()
        vec_data = self._load_vectors()

        state = {}
        if os.path.exists(JSON_PATH):
            with open(JSON_PATH, "r", encoding="utf-8") as f:
                state = json.load(f)

        state["vortex_version"] = "4.3"
        state["corpus_callosum_n4"] = {
            "total_vectors": len(vec_data["vectors"]),
            "active_vectors": vec_data["vectors"],
            "last_merge_epoch": round(time.time(), 2)
        }

        tmp = JSON_PATH + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(state, f, indent=2, ensure_ascii=False)
        os.replace(tmp, JSON_PATH)
        return state["corpus_callosum_n4"]

if __name__ == "__main__":
    acc = VortexCorpusCallosumN4()
    if len(sys.argv) >= 3 and sys.argv[1] == "add":
        nome = sys.argv[2]
        meta = " ".join(sys.argv[3:]) if len(sys.argv) > 3 else "Vetor ativo"
        res = acc.add_vector(nome, meta)
        print(f"[ACC_VECTOR_ADDED] {json.dumps(res, ensure_ascii=False)}")
    else:
        merged = acc.merge_into_bus()
        print(f"[ACC_MERGE_OK] {json.dumps(merged, indent=2, ensure_ascii=False)}")

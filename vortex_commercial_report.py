import datetime
import json
import os

BASE_DIR = os.path.join(
    os.environ.get("PREFIX", "/data/data/com.termux/files/usr"),
    "opt",
    "sistema_comercial",
)
DB_FILE = os.path.join(BASE_DIR, "vortex_db.json")
OUT_JSON = os.path.join(BASE_DIR, "vortex_commercial_brief.json")
OUT_MD = os.path.join(BASE_DIR, "vortex_commercial_brief.md")

HIGH_RISK_PORTS = {21, 23, 445, 3389, 5900}
MEDIUM_RISK_PORTS = {22, 80, 3306, 5432, 6379, 8080}


def score_port(port: int) -> tuple[int, str]:
    if port in HIGH_RISK_PORTS:
        return 25, "ALTO"
    if port in MEDIUM_RISK_PORTS:
        return 12, "MEDIO"
    return 5, "BAIXO"


def build_brief() -> None:
    os.makedirs(BASE_DIR, exist_ok=True)
    db = {}
    if os.path.exists(DB_FILE):
        with open(DB_FILE, "r", encoding="utf-8") as fh:
            loaded = json.load(fh)
            if isinstance(loaded, dict):
                db = loaded

    access_tests = db.get("access_control_tests", [])
    if not isinstance(access_tests, list):
        access_tests = []

    port_scans = db.get("port_scans", [])
    if not isinstance(port_scans, list):
        port_scans = []

    flaws = [t for t in access_tests if isinstance(t, dict) and t.get("potential_access_flaw") is True]
    flaw_points = len(flaws) * 35

    port_findings = []
    port_points = 0
    for scan in port_scans:
        if not isinstance(scan, dict):
            continue
        target = scan.get("target") or scan.get("resolved_ip") or "alvo_nao_informado"
        for p in scan.get("open_ports", []):
            try:
                p_num = int(p)
            except (TypeError, ValueError):
                continue
            pts, sev = score_port(p_num)
            port_points += pts
            port_findings.append({
                "target": target,
                "port": p_num,
                "severity": sev,
                "points": pts,
            })

    total_score = min(100, flaw_points + port_points)
    if total_score >= 70:
        risk_tier = "CRITICO"
    elif total_score >= 40:
        risk_tier = "ALTO"
    elif total_score >= 15:
        risk_tier = "MODERADO"
    else:
        risk_tier = "BAIXO"

    brief = {
        "generated_at": datetime.datetime.now().isoformat(),
        "system": db.get("system", "Vortex"),
        "persistence_path": BASE_DIR,
        "risk_score_0_100": total_score,
        "risk_tier": risk_tier,
        "summary": {
            "total_access_tests": len(access_tests),
            "potential_access_flaws": len(flaws),
            "port_findings_count": len(port_findings),
        },
        "access_flaw_items": flaws,
        "port_findings": port_findings,
    }

    with open(OUT_JSON, "w", encoding="utf-8") as fh:
        json.dump(brief, fh, indent=2, ensure_ascii=False)

    lines = [
        "# Relatório Técnico-Executivo — Vortex Audit",
        f"- **Gerado em:** {brief['generated_at']}",
        f"- **Score de Risco (0–100):** {total_score} ({risk_tier})",
        f"- **Testes de Controle de Acesso:** {len(access_tests)} | **Indícios de Falha:** {len(flaws)}",
        f"- **Portas Abertas Mapeadas:** {len(port_findings)}",
        "",
        "## Indícios de Falha de Controle de Acesso",
    ]
    if flaws:
        for item in flaws:
            lines.append(
                f"- [{item.get('test_id', 'TC')}] `{item.get('method', 'GET')}` "
                f"{item.get('url', '')} — status `{item.get('status')}` (ator: `{item.get('actor', '')}`)"
            )
    else:
        lines.append("- Nenhum indício marcado com `potential_access_flaw: true` até o momento.")

    lines.append("")
    lines.append("## Portas Abertas Pontuadas")
    if port_findings:
        for pf in port_findings:
            lines.append(
                f"- Alvo `{pf['target']}` — Porta `{pf['port']}/tcp` | Severidade: **{pf['severity']}** (+{pf['points']} pts)"
            )
    else:
        lines.append("- Nenhuma porta aberta registrada em `port_scans`.")

    with open(OUT_MD, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")

    print(f"Brief JSON: {OUT_JSON}")
    print(f"Brief MD:   {OUT_MD}")
    print(f"Score:      {total_score}/100 ({risk_tier})")


if __name__ == "__main__":
    build_brief()

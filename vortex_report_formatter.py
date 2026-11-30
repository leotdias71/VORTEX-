#!/usr/bin/env python3
import os, json, time
from pathlib import Path

PREFIX = os.environ.get("PREFIX", "/data/data/com.termux/files/usr")
BASE_DIR = Path(PREFIX) / "opt" / "sistema_comercial"

def find_latest_laudo(directory: Path):
    files = sorted(directory.glob("laudo_conformidade_*.json"), key=lambda p: p.stat().st_mtime, reverse=True)
    return files[0] if files else None

def format_laudo_to_markdown(laudo_path: Path) -> Path:
    data = json.loads(laudo_path.read_text(encoding="utf-8"))
    lines = [
        "# RELATÓRIO DE AUDITORIA DEFENSIVA E CONFORMIDADE HTTP/TLS",
        "",
        f"- **Sistema:** {data.get('sistema', 'Vortex v4.1 - AOSTJ')}",
        f"- **Data (UTC):** {data.get('data_utc', time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()))}",
        f"- **Checkpoint Hash:** `{data.get('checkpoint_hash', 'N/A')}`",
        f"- **Média de Conformidade:** {data.get('media_conformidade_pct', 0.0)}%",
        "",
        "## Resultados por Alvo",
        ""
    ]

    for item in data.get("resultados", []):
        url = item.get("url", "desconhecido")
        score = item.get("score_conformidade_pct", 0.0)
        present = ", ".join(item.get("cabecalhos_presentes", [])) or "Nenhum"
        missing = ", ".join(item.get("cabecalhos_ausentes", [])) or "Nenhum"
        lines.extend([
            f"### Alvo: {url}",
            f"- **Score de Cabeçalhos:** {score}%",
            f"- **Cabeçalhos Presentes:** {present}",
            f"- **Cabeçalhos Ausentes (Ação Recomendada):** {missing}",
        ])
        if "erro" in item:
            lines.append(f"- **Observação de Conexão:** {item['erro']}")
        lines.append("")

    out_path = laudo_path.with_suffix(".md")
    out_path.write_text("\n".join(lines).strip() + "\n", encoding="utf-8")
    return out_path

if __name__ == "__main__":
    latest = find_latest_laudo(BASE_DIR)
    if not latest:
        print(json.dumps({"status": "NO_LAUDO_FOUND", "dir": str(BASE_DIR)}, indent=2, ensure_ascii=False))
    else:
        md_file = format_laudo_to_markdown(latest)
        print(json.dumps({"status": "REPORT_GENERATED", "source": str(latest), "markdown_report": str(md_file)}, indent=2, ensure_ascii=False))

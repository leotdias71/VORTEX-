#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VORTEX v4.1 — Agente Reparador de Código (Nível 3)
Limpa artefatos de colagem no terminal, corrige formatação Python e valida via AST.
"""

import ast
import json
import os
import re
import sys
from datetime import datetime, timezone


def heal_python_source(raw_text: str) -> tuple[str, list[str]]:
    repairs = []
    text = raw_text.replace("\r\n", "\n").replace("\r", "\n")

    # Remove prompts residuais de colagem no início das linhas (ex: "> " ou ">>> ")
    cleaned_lines = []
    removed_prompts = 0
    for line in text.split("\n"):
        stripped_lead = re.sub(r"^(?:>{1,3}\s?)", "", line)
        if stripped_lead != line:
            removed_prompts += 1
        cleaned_lines.append(stripped_lead)
    if removed_prompts:
        repairs.append(f"Removidos {removed_prompts} prefixos de prompt '>' residuais.")

    joined = "\n".join(cleaned_lines)

    # Corrige fusão específica observada no print: "...(weights)> ara_res, out_h = run_ara(..."
    pattern_fused = re.compile(
        r"(aostj_res\s*=\s*run_aostj\(weights\))\s*>\s*(ara_res,\s*out_h\s*=\s*run_ara\([^\n]+)"
    )
    if pattern_fused.search(joined):
        joined = pattern_fused.sub(r"\1\n    \2", joined)
        repairs.append("Separadas instruções fundidas 'aostj_res' e 'ara_res' com indentação de 4 espaços.")

    # Garante quebra após ':' quando um bloco composto foi colado na mesma linha em casos simples
    joined = re.sub(r"\b(def\s+[a-zA-Z0-9_]+\([^)]*\)\s*(?:->\s*[^:]+)?):\s+([a-zA-Z_])", r"\1:\n    \2", joined)

    # Normaliza tabulações para 4 espaços
    if "\t" in joined:
        joined = joined.replace("\t", "    ")
        repairs.append("Substituídas tabulações por 4 espaços.")

    # Garante newline final
    if not joined.endswith("\n"):
        joined += "\n"
        repairs.append("Adicionada quebra de linha final.")

    return joined, repairs


def inspect_and_heal_file(target_path: str) -> dict:
    if not os.path.exists(target_path):
        return {"arquivo": target_path, "status": "AUSENTE", "sintaxe_valida": False, "reparos": []}

    with open(target_path, "r", encoding="utf-8", errors="replace") as f:
        original = f.read()

    healed, repairs = heal_python_source(original)

    syntax_ok = False
    syntax_error = None
    try:
        ast.parse(healed)
        syntax_ok = True
    except SyntaxError as exc:
        syntax_error = f"Linha {exc.lineno}: {exc.msg}"

    if healed != original:
        with open(target_path, "w", encoding="utf-8") as f:
            f.write(healed)

    return {
        "arquivo": target_path,
        "alterado": healed != original,
        "sintaxe_valida": syntax_ok,
        "erro_sintaxe": syntax_error,
        "reparos": repairs
    }


def main() -> None:
    base_dir = os.path.join(os.environ.get("PREFIX", os.path.expanduser("~/vortex_prefix")), "opt", "sistema_comercial")
    targets = sys.argv[1:] if len(sys.argv) > 1 else [
        os.path.join(base_dir, "aostj_ara_loop_audit.py"),
        os.path.join(base_dir, "apdve_db_validator.py")
    ]

    reports = [inspect_and_heal_file(p) for p in targets]
    db_path = os.path.join(base_dir, "vortex_db.json")
    db = {}
    if os.path.exists(db_path):
        try:
            with open(db_path, "r", encoding="utf-8") as f:
                db = json.load(f)
        except json.JSONDecodeError:
            db = {}

    db["vortex_versao"] = "4.1"
    db["agente_reparador_codigo"] = {
        "executado_em_utc": datetime.now(timezone.utc).isoformat(),
        "arquivos_auditados": reports
    }
    with open(db_path, "w", encoding="utf-8") as f:
        json.dump(db, f, indent=2, ensure_ascii=False)

    print(json.dumps({"status": "HEALER_CONCLUIDO", "relatorios": reports}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()

import json
import os
from pathlib import Path
from typing import Any, Dict, List

BASE_DIR = Path(os.environ.get("PREFIX", "")) / "opt/sistema_comercial"


def classificar_e_mapear(item: Path) -> Dict[str, Any]:
    caminho_str = str(item)
    if item.is_dir():
        return {
            "nome": item.name,
            "categoria": "SUBPASTA",
            "tamanho_bytes": None,
            "comando_leitura": f'ls -la "{caminho_str}"',
            "comando_execucao": None,
        }

    tamanho = item.stat().st_size
    sufixo = item.suffix.lower()

    if sufixo == ".py":
        return {
            "nome": item.name,
            "categoria": "PROGRAMA_PYTHON",
            "tamanho_bytes": tamanho,
            "comando_leitura": f'cat "{caminho_str}"',
            "comando_execucao": f'python3 "{caminho_str}"',
        }

    if sufixo in {".json", ".jsonl"}:
        return {
            "nome": item.name,
            "categoria": "ARQUIVO_DADOS_JSON",
            "tamanho_bytes": tamanho,
            "comando_leitura": f'cat "{caminho_str}"',
            "comando_execucao": None,
        }

    return {
        "nome": item.name,
        "categoria": "ARQUIVO_BINARIO_OU_OUTRO",
        "tamanho_bytes": tamanho,
        "comando_leitura": f'wc -c "{caminho_str}"',
        "comando_execucao": None,
    }


def inspecionar_ambiente() -> Dict[str, Any]:
    BASE_DIR.mkdir(parents=True, exist_ok=True)
    programas_py: List[Dict[str, Any]] = []
    arquivos_dados_bin: List[Dict[str, Any]] = []
    subpastas: List[Dict[str, Any]] = []

    for entry in sorted(BASE_DIR.iterdir(), key=lambda p: (not p.is_dir(), p.name.lower())):
        if entry.name.startswith("."):
            continue
        info = classificar_e_mapear(entry)
        if info["categoria"] == "SUBPASTA":
            subpastas.append(info)
        elif info["categoria"] == "PROGRAMA_PYTHON":
            programas_py.append(info)
        else:
            arquivos_dados_bin.append(info)

    return {
        "diretorio_base": str(BASE_DIR),
        "resumo": {
            "total_programas_py": len(programas_py),
            "total_arquivos_dados_bin": len(arquivos_dados_bin),
            "total_subpastas": len(subpastas),
        },
        "programas_py": programas_py,
        "arquivos_dados_bin": arquivos_dados_bin,
        "subpastas": subpastas,
    }


if __name__ == "__main__":
    print(json.dumps(inspecionar_ambiente(), ensure_ascii=False, indent=2))

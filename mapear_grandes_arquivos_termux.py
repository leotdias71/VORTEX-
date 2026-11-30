import json
import os
from pathlib import Path
from typing import Any, Dict, List


def mapear_raiz(raiz: Path, top_n: int = 15) -> Dict[str, Any]:
    if not raiz.exists():
        return {"raiz": str(raiz), "existe": False, "subpastas_top": [], "arquivos_top": []}

    subpastas_tamanho: List[Dict[str, Any]] = []
    arquivos_lista: List[Dict[str, Any]] = []
    total_bytes = 0

    for sub in sorted(raiz.iterdir(), key=lambda p: p.name.lower()):
        if sub.is_dir() and not sub.is_symlink():
            soma_sub = 0
            for atual, _, fnames in os.walk(sub, followlinks=False):
                for fn in fnames:
                    fp = Path(atual) / fn
                    try:
                        if not fp.is_symlink():
                            soma_sub += fp.stat().st_size
                    except OSError:
                        pass
            subpastas_tamanho.append({"subpasta": str(sub), "bytes": soma_sub})

    for atual, _, fnames in os.walk(raiz, followlinks=False):
        for fn in fnames:
            fp = Path(atual) / fn
            try:
                if not fp.is_symlink() and fp.is_file():
                    sz = fp.stat().st_size
                    total_bytes += sz
                    arquivos_lista.append({"arquivo": str(fp), "bytes": sz})
            except OSError:
                pass

    subpastas_ordenadas = sorted(subpastas_tamanho, key=lambda x: x["bytes"], reverse=True)[:top_n]
    arquivos_ordenados = sorted(arquivos_lista, key=lambda x: x["bytes"], reverse=True)[:top_n]

    return {
        "raiz": str(raiz),
        "existe": True,
        "total_arquivos_mapeados": len(arquivos_lista),
        "total_bytes_mapeados": total_bytes,
        "subpastas_top": subpastas_ordenadas,
        "arquivos_top": arquivos_ordenados,
    }


def executar_mapeamento(top_n: int = 15) -> Dict[str, Any]:
    prefix_str = os.environ.get("PREFIX", "").strip()
    home_str = os.environ.get("HOME", "").strip()

    raizes: List[Path] = []
    if prefix_str:
        raizes.append(Path(prefix_str))
    if home_str and Path(home_str) not in raizes:
        raizes.append(Path(home_str))

    resultados = [mapear_raiz(r, top_n=top_n) for r in raizes]
    return {
        "status_mapeamento": "CONCLUIDO_SOMENTE_LEITURA",
        "top_n": top_n,
        "raizes": resultados,
    }


if __name__ == "__main__":
    print(json.dumps(executar_mapeamento(top_n=15), ensure_ascii=False, indent=2))

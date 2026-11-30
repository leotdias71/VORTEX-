import functools
import http.server
import os
import shutil
import socketserver
import sys

BASE_DIR = os.path.join(
    os.environ.get("PREFIX", "/data/data/com.termux/files/usr"),
    "opt",
    "sistema_comercial",
)
REPO_DIR = os.path.expanduser("~/VORTEX-")
ARTIFACTS = [
    "http_headers_audit.py",
    "run_headers_from_file.py",
    "proto_audit_probe.py",
    "vortex_integrate_all.py",
    "vortex_manifest_builder.py",
    "vortex_strict_auth_guard.py",
    "vortex_export_bundle.py",
    "vortex_validate_and_prep_repo.py",
    "vortex_repo_helper.py",
    "run_vortex_pipeline.sh",
    "vortex_db.json",
    "vortex_commercial_brief.md",
    "vortex_executive_report.html",
]


def stage_artifacts() -> None:
    if not os.path.isdir(REPO_DIR):
        print(f"Diretorio do repositorio nao encontrado em {REPO_DIR}; etapa de copia ignorada.")
        return
    copied = 0
    for name in ARTIFACTS:
        src = os.path.join(BASE_DIR, name)
        if os.path.isfile(src):
            shutil.copy2(src, os.path.join(REPO_DIR, name))
            copied += 1
    print(f"Artefatos copiados para {REPO_DIR}: {copied}")


def serve_report(port: int = 8080) -> None:
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=BASE_DIR)
    with socketserver.TCPServer(("127.0.0.1", port), handler) as httpd:
        print(f"Servidor local ativo em http://127.0.0.1:{port}/vortex_executive_report.html (Ctrl+C para encerrar)")
        httpd.serve_forever()


def main() -> None:
    mode = sys.argv[1].strip().lower() if len(sys.argv) >= 2 else "stage"
    port = int(sys.argv[2]) if len(sys.argv) >= 3 else 8080
    if mode in ("stage", "all"):
        stage_artifacts()
    if mode in ("serve", "all"):
        serve_report(port)


if __name__ == "__main__":
    main()

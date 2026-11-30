import getpass, json, os, subprocess
from datetime import datetime, timezone
from pathlib import Path

base = Path(os.environ.get("PREFIX", "/data/data/com.termux/files/usr")) / "opt" / "sistema_comercial"
db_path = base / "vortex_db.json"
repo_url = "https://github.com/leotdias71/VORTEX-.git"

token = os.environ.get("GITHUB_PAT_VORTEX", "").strip()
if not token:
    digitado = getpass.getpass("GITHUB_PAT_VORTEX nao esta na RAM. Cole aqui (ou Enter p/ cancelar): ")
    if digitado.strip():
        token = digitado.strip()
        os.environ["GITHUB_PAT_VORTEX"] = token

db = json.loads(db_path.read_text(encoding="utf-8")) if db_path.exists() else {}
if not token:
    db["git_push_prep"] = {
        "utc": datetime.now(timezone.utc).isoformat(),
        "repo": repo_url,
        "token_na_ram": False,
        "status": "AGUARDANDO_PAT_GITHUB"
    }
    db_path.write_text(json.dumps(db, indent=2, ensure_ascii=False), encoding="utf-8")
    print("SEM_TOKEN_NA_RAM | Cadastre o PAT do GitHub quando tiver em maos.")
else:
    auth_url = f"https://leotdias71:{token}@github.com/leotdias71/VORTEX-.git"
    proc = subprocess.run(["git", "-C", str(base), "push", auth_url, "HEAD"], capture_output=True, text=True)
    ok = proc.returncode == 0
    db["git_push_prep"] = {
        "utc": datetime.now(timezone.utc).isoformat(),
        "repo": repo_url,
        "token_na_ram": True,
        "push_sucesso": ok,
        "status": "PUSH_CONCLUIDO" if ok else "FALHA_PUSH_VERIFICAR_PERMISSOES"
    }
    db_path.write_text(json.dumps(db, indent=2, ensure_ascii=False), encoding="utf-8")
    print("PUSH_OK" if ok else "PUSH_FALHOU | Verifique escopo do PAT no repositorio leotdias71/VORTEX-")

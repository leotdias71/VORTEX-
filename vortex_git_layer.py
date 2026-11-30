import getpass, hashlib, json, os, subprocess
from datetime import datetime, timezone
from pathlib import Path

base = Path(os.environ.get("PREFIX", "/data/data/com.termux/files/usr")) / "opt" / "sistema_comercial"
base.mkdir(parents=True, exist_ok=True)
db_path = base / "vortex_db.json"
repo_url = "https://github.com/leotdias71/VORTEX-.git"

git_ok = (base / ".git").exists()
status_linhas = []
if git_ok:
    st = subprocess.run(["git", "-C", str(base), "status", "-s"], capture_output=True, text=True)
    status_linhas = [ln for ln in st.stdout.splitlines() if ln.strip()]

token = os.environ.get("GITHUB_PAT_VORTEX", "").strip()
if not token:
    digitado = getpass.getpass("GITHUB_PAT_VORTEX nao esta na RAM. Cole agora (ou Enter p/ pular push): ")
    if digitado.strip():
        token = digitado.strip()
        os.environ["GITHUB_PAT_VORTEX"] = token

push_executado = False
push_sucesso = False
fp_token = hashlib.sha256(token.encode()).hexdigest()[:12] if token else None

if git_ok and token:
    push_executado = True
    auth_url = f"https://leotdias71:{token}@github.com/leotdias71/VORTEX-.git"
    res_push = subprocess.run(["git", "-C", str(base), "push", auth_url, "HEAD"], capture_output=True, text=True)
    push_sucesso = res_push.returncode == 0

db = json.loads(db_path.read_text(encoding="utf-8")) if db_path.exists() else {}
db["camada_4_git_integrada"] = {
    "utc": datetime.now(timezone.utc).isoformat(),
    "arquitetura": "Vortex v4.1",
    "agentes": ["APDVE", "AOSTJ", "ARA"],
    "repositorio": repo_url,
    "origem_arquitetura": "Video VNNinT-X-T8 + Camadas 1, 2 e 3 integradas",
    "git_inicializado": git_ok,
    "itens_pendentes_git": len(status_linhas),
    "token_na_ram": bool(token),
    "fingerprint_token": fp_token,
    "push_executado": push_executado,
    "push_sucesso": push_sucesso,
    "segredo_em_disco": False,
    "status": "CAMADA_4_GIT_OK" if (not push_executado or push_sucesso) else "CAMADA_4_PUSH_VERIFICAR_TOKEN"
}
db_path.write_text(json.dumps(db, indent=2, ensure_ascii=False), encoding="utf-8")
print("CAMADA_4_GIT_OK | git:", git_ok, "| token_ram:", bool(token), "| push_ok:", push_sucesso)

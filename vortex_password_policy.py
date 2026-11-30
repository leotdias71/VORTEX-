import getpass, hashlib, json, math, os, re
from datetime import datetime, timezone
from pathlib import Path

base = Path(os.environ.get("PREFIX", "/data/data/com.termux/files/usr")) / "opt" / "sistema_comercial"
base.mkdir(parents=True, exist_ok=True)
db_path = base / "vortex_db.json"

def calcular_entropia_bits(senha: str) -> float:
    if not senha:
        return 0.0
    alfabeto = 0
    if re.search(r"[a-z]", senha):
        alfabeto += 26
    if re.search(r"[A-Z]", senha):
        alfabeto += 26
    if re.search(r"[0-9]", senha):
        alfabeto += 10
    if re.search(r"[^a-zA-Z0-9]", senha):
        alfabeto += 32
    if alfabeto == 0:
        alfabeto = 26
    return round(len(senha) * math.log2(alfabeto), 2)

def avaliar_politica_senha(senha: str) -> dict:
    entropia = calcular_entropia_bits(senha)
    padroes_fracos = []
    if len(senha) < 12:
        padroes_fracos.append("COMPRIMENTO_MENOR_12")
    if re.search(r"(1234|abcd|qwerty|admin|vortex|senha|password)", senha, re.IGNORECASE):
        padroes_fracos.append("PADRAO_PREVISIVEL_OU_DICIONARIO")
    if re.fullmatch(r"[a-zA-Z]+|[0-9]+", senha):
        padroes_fracos.append("CLASSE_UNICA_CARACTERES")

    if entropia >= 70 and not padroes_fracos:
        classificacao = "FORTE_ALTA_ENTROPIA"
    elif entropia >= 50:
        classificacao = "MODERADA_REQUER_KDF_E_MFA"
    else:
        classificacao = "FRACA_ALTO_RISCO_DICIONARIO_MUTACAO"

    return {
        "tamanho_caracteres": len(senha),
        "entropia_estimada_bits": entropia,
        "indicadores_risco": padroes_fracos,
        "classificacao": classificacao,
        "kdf_obrigatorio": "Argon2id (m>=65536 KiB, t>=3, p>=1) + Pepper HMAC-SHA512",
        "senha_salva_em_disco": False
    }

senha_teste = getpass.getpass("Senha de teste (avaliada so na RAM, nao salva): ")
parecer = avaliar_politica_senha(senha_teste or "Vortex#Seguranca2026!")
senha_teste = ""

db = json.loads(db_path.read_text(encoding="utf-8")) if db_path.exists() else {}
db["password_policy_audit"] = {
    "utc": datetime.now(timezone.utc).isoformat(),
    "arquitetura": "Vortex v4.1",
    "agentes_ativos": ["ARA", "AOSTJ", "APDVE", "AVS", "AGC", "M2M-T"],
    "parecer_local": parecer,
    "lacunas_mapeadas": [
        "Coletor de superficie e portas/cabecalhos autorizados (AVS)",
        "Correlacao de CVEs e severidade de risco",
        "Pipeline Transformer e transformadores permanentes M2M (Colab AEO -> Termux)",
        "Trilha de compliance e escopo autorizado (AGC)"
    ],
    "status": "PASSWORD_POLICY_E_GAP_ANALYSIS_OK"
}
db_path.write_text(json.dumps(db, indent=2, ensure_ascii=False), encoding="utf-8")
print("PASSWORD_POLICY_E_GAP_ANALYSIS_OK | entropia_bits:", parecer["entropia_estimada_bits"], "| nivel:", parecer["classificacao"])

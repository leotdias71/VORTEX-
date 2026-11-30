import hashlib, json, os
from datetime import datetime, timezone
from pathlib import Path

base = Path(os.environ.get("PREFIX", "/data/data/com.termux/files/usr")) / "opt" / "sistema_comercial"
base.mkdir(parents=True, exist_ok=True)
db_path = base / "vortex_db.json"
regras_path = base / "m2m_transformer_rules.json"

regras_destiladas_colab = {
    "origem_ml": "GOOGLE_COLAB_AEO_TRANSFORMER",
    "destino_execucao": "TERMUX_M2M_T_LOCAL",
    "regras_mutacao_prioritarias": ["leet_basico", "ano_atual", "sufixo_simbolo"],
    "alvos_auditoria_prioritarios": ["kdf_fraco_md5_sha1", "permissao_arquivo_aberta", "exposicao_token_em_disco"],
    "limite_inferencia_local_ms": 250
}

regras_path.write_text(json.dumps(regras_destiladas_colab, indent=2, ensure_ascii=False), encoding="utf-8")
assinatura_regras = hashlib.sha256(regras_path.read_bytes()).hexdigest()

db = json.loads(db_path.read_text(encoding="utf-8")) if db_path.exists() else {}
db["m2m_transformer_bridge"] = {
    "utc": datetime.now(timezone.utc).isoformat(),
    "arquitetura": "Vortex v4.1",
    "agentes": ["M2M-T", "AEO", "APDVE"],
    "repositorio": "leotdias71/VORTEX-",
    "arquivo_regras": regras_path.name,
    "sha256_regras": assinatura_regras,
    "total_regras_mutacao": len(regras_destiladas_colab["regras_mutacao_prioritarias"]),
    "segredo_em_disco": False,
    "status": "M2M_TRANSFORMER_BRIDGE_OK"
}
db_path.write_text(json.dumps(db, indent=2, ensure_ascii=False), encoding="utf-8")
print("M2M_TRANSFORMER_BRIDGE_OK | sha256_prefixo:", assinatura_regras[:16])

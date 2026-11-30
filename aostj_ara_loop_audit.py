#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json
import math
import os
from datetime import datetime, timezone
import numpy as np


def spectral_norm(mat: np.ndarray, iters: int = 12) -> float:
    if mat.ndim != 2 or mat.size == 0:
        return 0.0
    rng = np.random.default_rng(7)
    v = rng.normal(size=(mat.shape[1],))
    n = np.linalg.norm(v)
    if n == 0.0:
        return 0.0
    v /= n
    val = 0.0
    for _ in range(iters):
        u = mat @ v
        nu = np.linalg.norm(u)
        if nu == 0.0:
            return 0.0
        u /= nu
        vn = mat.T @ u
        nvn = np.linalg.norm(vn)
        if nvn == 0.0:
            return 0.0
        v = vn / nvn
        val = float(u @ (mat @ v))
    return abs(val)


def run_aostj(weights: dict, loops: int = 6, alpha: float = 0.5, eps: float = 1e-2) -> dict:
    norms = {k: round(spectral_norm(w), 4) for k, w in weights.items()}
    d = weights["W_q"].shape[0]
    rng = np.random.default_rng(42)
    h0 = rng.normal(0.0, 1.0, (8, d))
    hp = h0 + eps * rng.normal(0.0, 1.0, (8, d))
    we = 0.5 * (weights["W_q"] + weights["W_k"]) / max(1.0, math.sqrt(d))
    drifts = []
    for k in range(1, loops + 1):
        h0 = np.tanh(h0 + alpha * (h0 @ we))
        hp = np.tanh(hp + alpha * (hp @ we))
        r = float(np.linalg.norm(hp - h0) / (np.linalg.norm(h0) + 1e-12))
        drifts.append({"loop": k, "drift": round(r, 6)})
    ok = all(math.isfinite(x["drift"]) for x in drifts)
    return {
        "agente": "AOSTJ_NIVEL_3",
        "normas": norms,
        "maior_norma": max(norms.values()) if norms else 0.0,
        "drifts": drifts,
        "status": "APROVADO_ESTAVEL" if ok else "REPROVADO_INSTAVEL"
    }


def run_ara(weights: dict, x: np.ndarray, loops: int = 4, alpha: float = 0.5) -> tuple[dict, np.ndarray]:
    qstore = {}
    info = {}
    b_fp = 0
    b_q = 0
    for k, w in weights.items():
        mx = float(np.max(np.abs(w)))
        sc = mx / 127.0 if mx > 0.0 else 1.0
        q = np.clip(np.round(w / sc), -127, 127).astype(np.int8)
        dq = q.astype(np.float64) * sc
        sqnr = 10.0 * math.log10((float(np.mean(w ** 2)) + 1e-12) / (float(np.mean((w - dq) ** 2)) + 1e-12))
        b_fp += w.nbytes
        b_q += q.nbytes
        qstore[k] = {"q": q, "sc": sc}
        info[k] = {"scale": round(sc, 8), "sqnr_db": round(sqnr, 2)}

    h = x.astype(np.float64)
    d = h.shape[-1]
    inv_sqrt_d = 1.0 / math.sqrt(d)
    for _ in range(loops):
        wq = qstore["W_q"]["q"].astype(np.float64) * qstore["W_q"]["sc"]
        wk = qstore["W_k"]["q"].astype(np.float64) * qstore["W_k"]["sc"]
        wv = qstore["W_v"]["q"].astype(np.float64) * qstore["W_v"]["sc"]
        w1 = qstore["W_1"]["q"].astype(np.float64) * qstore["W_1"]["sc"]
        w2 = qstore["W_2"]["q"].astype(np.float64) * qstore["W_2"]["sc"]
        att = (h @ wq) @ (h @ wk).T * inv_sqrt_d
        att = att - np.max(att, axis=-1, keepdims=True)
        pr = np.exp(att)
        pr /= np.sum(pr, axis=-1, keepdims=True)
        ctx = pr @ (h @ wv)
        ffn = np.maximum(0.0, (h + alpha * ctx) @ w1) @ w2
        h = np.tanh(h + alpha * (ctx + 0.5 * ffn))

    return {
        "agente": "ARA_NIVEL_1",
        "bytes_fp": b_fp,
        "bytes_int8": b_q,
        "compressao": round(b_fp / max(1, b_q), 2),
        "tensores": info
    }, h


def main() -> None:
    d_model, d_ff = 64, 128
    rng = np.random.default_rng(2026)
    weights = {
        "W_q": rng.normal(0.0, 0.02, (d_model, d_model)),
        "W_k": rng.normal(0.0, 0.02, (d_model, d_model)),
        "W_v": rng.normal(0.0, 0.02, (d_model, d_model)),
        "W_1": rng.normal(0.0, 0.02, (d_model, d_ff)),
        "W_2": rng.normal(0.0, 0.02, (d_ff, d_model))
    }
    aostj_res = run_aostj(weights)
    ara_res, out_h = run_ara(weights, rng.normal(0.0, 1.0, (16, d_model)))

    db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "vortex_db.json")
    db = {}
    if os.path.exists(db_path):
        try:
            with open(db_path, "r", encoding="utf-8") as f:
                db = json.load(f)
        except json.JSONDecodeError:
            db = {}

    db["vortex_versao"] = "4.1"
    db["auditoria_aostj_espectral"] = aostj_res
    db["quantizacao_ara_int8"] = ara_res
    db["inferencia_int8_resumo"] = {
        "shape": list(out_h.shape),
        "norma_saida": round(float(np.linalg.norm(out_h)), 6),
        "utc": datetime.now(timezone.utc).isoformat()
    }

    with open(db_path, "w", encoding="utf-8") as f:
        json.dump(db, f, indent=2, ensure_ascii=False)

    print(json.dumps({"status": "OK", "db": db_path, "aostj": aostj_res["status"], "compressao": ara_res["compressao"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()

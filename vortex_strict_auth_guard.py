import hmac
import json
import os
import sys


def verify_secret_strict(provided: object, expected: object) -> dict:
    # Bloqueia payloads nao-string (ex.: listas/dicts decodificados de JSON ou query arrays)
    if not isinstance(provided, str) or not isinstance(expected, str):
        return {
            "authenticated": False,
            "reason": "type_mismatch_rejected",
            "provided_type": type(provided).__name__,
            "expected_type": type(expected).__name__,
        }

    if not provided or not expected:
        return {
            "authenticated": False,
            "reason": "empty_credential_rejected",
        }

    # Comparacao estrita em tempo constante (imune a coercao '0e...' e timing attacks)
    matched = hmac.compare_digest(
        provided.encode("utf-8"),
        expected.encode("utf-8"),
    )
    return {
        "authenticated": bool(matched),
        "reason": "ok" if matched else "digest_mismatch",
    }


def main() -> None:
    if len(sys.argv) < 3:
        print("Uso: python vortex_strict_auth_guard.py <valor_recebido> <valor_esperado>")
        sys.exit(1)

    res = verify_secret_strict(sys.argv[1], sys.argv[2])
    print(json.dumps(res, ensure_ascii=False))


if __name__ == "__main__":
    main()

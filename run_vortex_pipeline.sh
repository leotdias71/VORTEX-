#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail

BASE_DIR="$PREFIX/opt/sistema_comercial"
TARGET_HOST="${1:-127.0.0.1}"
URL_LIST="${2:-$BASE_DIR/alvos_autorizados.txt}"

echo "=== [1/4] AUDITORIA DE CABECALHOS HTTP ==="
if [ -f "$BASE_DIR/run_headers_from_file.py" ] && [ -f "$URL_LIST" ]; then
  python "$BASE_DIR/run_headers_from_file.py" "$URL_LIST" || true
else
  echo "Aviso: run_headers_from_file.py ou $URL_LIST ausente; etapa ignorada."
fi

echo "=== [2/4] SONDAGEM DE PROTOCOLOS (TLS/MQTT/SSDP) ==="
if [ -f "$BASE_DIR/proto_audit_probe.py" ]; then
  python "$BASE_DIR/proto_audit_probe.py" "$TARGET_HOST" all || true
else
  echo "Aviso: proto_audit_probe.py ausente; etapa ignorada."
fi

echo "=== [3/4] INTEGRACAO AO VORTEX_DB E SCORE COMERCIAL ==="
if [ -f "$BASE_DIR/vortex_integrate_all.py" ]; then
  python "$BASE_DIR/vortex_integrate_all.py"
else
  echo "Aviso: vortex_integrate_all.py ausente; etapa ignorada."
fi

echo "=== [4/4] ATUALIZACAO DO MANIFESTO DE INTEGRIDADE ==="
if [ -f "$BASE_DIR/vortex_manifest_builder.py" ]; then
  python "$BASE_DIR/vortex_manifest_builder.py"
else
  echo "Aviso: vortex_manifest_builder.py ausente; etapa ignorada."
fi

echo "=== PIPELINE CONCLUIDO ==="
ls -lh "$BASE_DIR"/*.json "$BASE_DIR"/*.md 2>/dev/null || true

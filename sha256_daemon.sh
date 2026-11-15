#!/data/data/com.termux/files/usr/bin/bash
TARGET_DIR="$PREFIX/opt/sistema_comercial"
LOCK_FILE="$TARGET_DIR/.vortex_sha.lock"
CHECKSUM_FILE="$TARGET_DIR/vortex_checksums.log"
TMP_CHECKSUM="$TARGET_DIR/.vortex_checksums.tmp"
INTERVAL=5

mkdir -p "$TARGET_DIR"

while true; do
    (
        flock -x 200 || exit 1
        find "$TARGET_DIR" -type f ! -name ".*" ! -name "*.log" -exec sha256sum {} + > "$TMP_CHECKSUM" 2>/dev/null
        mv -f "$TMP_CHECKSUM" "$CHECKSUM_FILE"
    ) 200>"$LOCK_FILE"
    sleep "$INTERVAL"
done

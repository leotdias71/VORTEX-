#!/data/data/com.termux/files/usr/bin/bash
MOD_DIR="$PREFIX/opt/sistema_comercial/modulos"
DIR_ALVO="$1"
APK_ALVO="$2"

if [ -z "$DIR_ALVO" ] && [ -z "$APK_ALVO" ]; then
  echo "[ERRO VORTEX BATCH] Informe ao menos um alvo: <diretorio_projeto> [caminho_arquivo.apk]"
  exit 1
fi

if [ -n "$DIR_ALVO" ]; then
  python3 "$MOD_DIR/iara_sast_android.py" "$DIR_ALVO"
fi

if [ -n "$APK_ALVO" ]; then
  python3 "$MOD_DIR/iara_apk_triage.py" "$APK_ALVO"
fi

python3 "$MOD_DIR/vortex_sync_report.py"

#!/data/data/com.termux/files/usr/bin/bash
echo "=== [AGENTE AC/AOSTJ: PURGA DE CACHE E RAM ANDROID] ==="
adb shell pm trim-caches 1024M
adb shell am force-stop com.android.chrome
adb shell am kill-all
sync
echo "--- MEMORIA LIBERADA (STATUS ATUAL) ---"
free -h

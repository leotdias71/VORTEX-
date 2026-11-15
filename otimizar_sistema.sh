#!/data/data/com.termux/files/usr/bin/bash
mkdir -p "$PREFIX/opt/sistema_comercial"
apt-get clean -y 2>/dev/null
apt-get autoremove -y 2>/dev/null
pkg clean 2>/dev/null
rm -rf $PREFIX/tmp/* 2>/dev/null
rm -rf ~/.cache/* 2>/dev/null
find $PREFIX/ -type f -name "*.pyc" -delete 2>/dev/null
find $PREFIX/ -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null
df -h $PREFIX
ps aux | sort -rk 3,3 | head -n 6

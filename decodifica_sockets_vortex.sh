#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail

BASE_DIR="$PREFIX/opt/sistema_comercial"
DB_FILE="$BASE_DIR/vortex_db.json"
LOG_FILE="$BASE_DIR/sockets_decodificados.log"
TIMESTAMP=$(date -Iseconds)

hex_to_ipv4() {
  local hex_ip="$1"
  if [ "${#hex_ip}" -eq 8 ]; then
    local b1=$((16#${hex_ip:6:2}))
    local b2=$((16#${hex_ip:4:2}))
    local b3=$((16#${hex_ip:2:2}))
    local b4=$((16#${hex_ip:0:2}))
    printf "%d.%d.%d.%d" "$b1" "$b2" "$b3" "$b4"
  else
    printf "%s" "$hex_ip"
  fi
}

tcp_state_label() {
  case "$1" in
    01) echo "01(ESTABLISHED-ativa)" ;;
    02) echo "02(SYN_SENT)" ;;
    03) echo "03(SYN_RECV)" ;;
    04) echo "04(FIN_WAIT1)" ;;
    05) echo "05(FIN_WAIT2)" ;;
    06) echo "06(TIME_WAIT)" ;;
    07) echo "07(CLOSE)" ;;
    08) echo "08(CLOSE_WAIT)" ;;
    0A) echo "0A(LISTEN-escuta)" ;;
    *)  echo "$1(OUTRO)" ;;
  esac
}

echo "=== [VORTEX_DECODIFICADOR_SOCKETS_TERMUX] | $TIMESTAMP ===" | tee "$LOG_FILE"
echo "Explicacao: Cada linha abaixo traduz Local(IP:Porta) -> Remoto(IP:Porta) e o estado TCP do kernel." | tee -a "$LOG_FILE"

TOTAL_TCP=0
if [ -r /proc/net/tcp ]; then
  while read -r _ local_addr rem_addr state _; do
    [ "$local_addr" = "local_address" ] && continue
    TOTAL_TCP=$((TOTAL_TCP + 1))
    l_ip_hex="${local_addr%%:*}"
    l_port_hex="${local_addr##*:}"
    r_ip_hex="${rem_addr%%:*}"
    r_port_hex="${rem_addr##*:}"

    l_ip=$(hex_to_ipv4 "$l_ip_hex")
    r_ip=$(hex_to_ipv4 "$r_ip_hex")
    l_port=$((16#$l_port_hex))
    r_port=$((16#$r_port_hex))
    st_desc=$(tcp_state_label "$state")

    echo "  [TCP #$TOTAL_TCP] Local: $l_ip:$l_port -> Remoto: $r_ip:$r_port | Estado: $st_desc" | tee -a "$LOG_FILE"
  done < /proc/net/tcp
fi

TOTAL_UDP=0
if [ -r /proc/net/udp ]; then
  while read -r _ local_addr rem_addr state _; do
    [ "$local_addr" = "local_address" ] && continue
    TOTAL_UDP=$((TOTAL_UDP + 1))
    l_ip_hex="${local_addr%%:*}"
    l_port_hex="${local_addr##*:}"
    r_ip_hex="${rem_addr%%:*}"
    r_port_hex="${rem_addr##*:}"

    l_ip=$(hex_to_ipv4 "$l_ip_hex")
    r_ip=$(hex_to_ipv4 "$r_ip_hex")
    l_port=$((16#$l_port_hex))
    r_port=$((16#$r_port_hex))

    echo "  [UDP #$TOTAL_UDP] Local: $l_ip:$l_port -> Remoto: $r_ip:$r_port | EstadoCod: $state" | tee -a "$LOG_FILE"
  done < /proc/net/udp
fi

cat << JSON > "$DB_FILE"
{
  "sistema": "Vortex",
  "versao": "4.1",
  "ambiente": "TERMUX",
  "modulo": "decodifica_sockets_vortex",
  "timestamp": "$TIMESTAMP",
  "resumo_rede": {
    "total_tcp_ipv4": $TOTAL_TCP,
    "total_udp_ipv4": $TOTAL_UDP
  },
  "log_referencia": "$LOG_FILE"
}
JSON

echo "Resumo: $TOTAL_TCP entradas TCP IPv4 e $TOTAL_UDP entradas UDP IPv4 decodificadas. Log salvo em $LOG_FILE." | tee -a "$LOG_FILE"

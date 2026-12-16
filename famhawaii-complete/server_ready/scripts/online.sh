#!/usr/bin/env bash
# ดูจำนวนผู้เล่นออนไลน์แต่ละห้อง:   bash scripts/online.sh
#   bash scripts/online.sh watch   -> อัปเดตทุก 5 วินาที (กด Ctrl+C ออก)
# นับจากการเชื่อมต่อ TCP ของผู้เล่นที่เข้าพอร์ตของแต่ละห้อง (ไม่ต้องใช้ฐานข้อมูล)
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; ENV="$ROOT/config/famhawaii.env"
get() { awk -F= -v k="$1" '$1==k{gsub(/[^0-9]/,"",$2);print $2}' "$ENV" 2>/dev/null; }
N=$(get FH_CHANNELS); N=${N:-4}; P=$(get FH_GAME_PORT); P=${P:-4101}
NAME="คริส"
show() {
  local total=0 k port c
  echo "==== ผู้เล่นออนไลน์  $(date '+%d/%m/%Y %H:%M:%S') ===="
  for ((k=1;k<=N;k++)); do
    port=$((P+(k-1)*10))
    c=$(ss -Htn state established "( sport = :$port )" 2>/dev/null | awk '$4 !~ /^127\./ && $4 !~ /^\[::ffff:127\./' | wc -l)
    if [ "$k" = 1 ]; then d="$ROOT/run/GameServer.pid"; else d="$ROOT/run/GameServer_ch$k.pid"; fi
    if [ -f "$d" ] && kill -0 "$(cat "$d")" 2>/dev/null; then st="$c คน"; else st="ปิดอยู่"; c=0; fi
    printf "  ห้อง %s-%d (พอร์ต %d) : %s\n" "$NAME" "$k" "$port" "$st"
    total=$((total+c))
  done
  echo "  รวมทั้งหมด : $total คน"
}
if [ "${1:-}" = watch ]; then while true; do clear; show; sleep 5; done; else show; fi

#!/usr/bin/env bash
# =============================================================================
# เปลี่ยน IP สาธารณะของเซิร์ฟเวอร์: แก้ config ตัวเซิร์ฟ + รีสตาร์ท
# ใช้:  sudo bash set_ip_vps.sh --ip x.x.x.x
# หมายเหตุ: ผู้เล่นถือไฟล์เกมที่มี IP เก่าใน sl.dta อยู่ — ต้องสร้างไฟล์เกมแจกใหม่
#           (bash make_client_pack.sh --ip x.x.x.x) แล้วแจกให้ผู้เล่นโหลดแทนชุดเดิม
# =============================================================================
set -euo pipefail

IP_ARG=""
while [ $# -gt 0 ]; do
  case "$1" in
    --ip) IP_ARG="${2:-}"; shift 2;;
    *) echo "ไม่รู้จักตัวเลือก: $1"; exit 1;;
  esac
done
[ "$(id -u)" = "0" ] || { echo "ต้องรันด้วย sudo/root"; exit 1; }
[ -n "$IP_ARG" ] || { echo "ใช้: sudo bash set_ip_vps.sh --ip x.x.x.x"; exit 1; }
python3 -c "import ipaddress,sys; ipaddress.IPv4Address(sys.argv[1])" "$IP_ARG" || { echo "IP ไม่ถูกต้อง: $IP_ARG"; exit 1; }

ROOT_DIR=/opt/lc2015
P=$(sed 's/^P=//' "$ROOT_DIR/server_path.txt" 2>/dev/null || true)
[ -n "$P" ] && [ -d "$P/ServerRelease" ] || { echo "ไม่พบเซิร์ฟเวอร์ที่ติดตั้งไว้ ($ROOT_DIR/server_path.txt) — รัน install_vps.sh ก่อน"; exit 1; }
echo "Server dir: $P  ->  IP ใหม่: $IP_ARG"

grep -rn '127\.0\.0\.1' "$P/ServerRelease" --include='newStobm.bin' --include='*.xml' --include='*.ini' --include='*.cfg' --include='*.conf' 2>/dev/null | grep -iE 'EX_IP|ServerIP|LoginIP|SvIP|^[^:]*:[0-9]+:IP=' | head -30 || true
find "$P/ServerRelease" \( -name 'newStobm.bin' -o -name '*.xml' -o -name '*.ini' -o -name '*.cfg' -o -name '*.conf' \) -print0 | while IFS= read -r -d '' f; do
  cp -n "$f" "$f.bak" 2>/dev/null || true
  sed -i -E "s/^((EX_IP|IP|ServerIP|LoginIP|SvIP)[^=]*=\")?127\.0\.0\.1(\")?/\1$IP_ARG\2/I" "$f"
  sed -i -E "s/^((EX_IP|IP|ServerIP|LoginIP|SvIP)[^=]*=\")?localhost(\")?/\1$IP_ARG\2/I" "$f"
done
echo "$IP_ARG" > "$ROOT_DIR/public_ip.txt"
echo "--- หลังแก้ ---"
grep -rhn -E '^(EX_IP|IP|ServerIP|LoginIP|SvIP)' "$P/ServerRelease" --include='newStobm.bin' 2>/dev/null | head -20 || true

systemctl restart lc2015 2>/dev/null || bash "$P/start_all.sh"
for i in $(seq 1 30); do
  if ss -lntn 2>/dev/null | grep -q ':4101'; then echo "4101 up"; break; fi
  sleep 10
done
ss -lntp 2>/dev/null | grep -E ':(4001|4101)\b' || true
echo ""
echo "IP เซิร์ฟเวอร์ตอนนี้: $IP_ARG"
echo "ขั้นตอนแจกไฟล์เกมใหม่ให้ผู้เล่น:"
echo "  bash vps-deploy/make_client_pack.sh --ip $IP_ARG"

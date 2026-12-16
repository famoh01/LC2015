#!/usr/bin/env bash
# เปลี่ยน IP เซิร์ฟเวอร์ (คำสั่งเดียว):   bash scripts/set_ip.sh
#   ไม่ใส่อะไร  -> โปรแกรมตรวจหา IP ให้ แล้วถามยืนยัน
#   bash scripts/set_ip.sh auto         -> ตรวจหา IP สาธารณะเองทุกครั้งที่เปิดเซิร์ฟ (แนะนำ)
#   bash scripts/set_ip.sh 103.1.2.3    -> ใช้ IP นี้
# จากนั้นรีสตาร์ทเซิร์ฟให้อัตโนมัติ (ถ้ากำลังเปิดอยู่)
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; ENV="$ROOT/config/famhawaii.env"
[ -f "$ENV" ] || cp "$ROOT/config/famhawaii.env.example" "$ENV"
cur=$(awk -F= '$1=="FH_PUBLIC_IP"{print $2}' "$ENV")
pub=$(python3 -c 'import sys; sys.path.insert(0,"'"$ROOT"'/scripts"); import configure; print(configure.detect_public_ip())' 2>/dev/null || echo "")
nic=$(hostname -I 2>/dev/null | awk '{print $1}')
new=${1:-}
if [ -z "$new" ]; then
  echo "================ Fam Hawaii : ตั้งค่า IP ================"
  echo " ค่าปัจจุบัน         : ${cur:-ไม่มี}"
  echo " IP สาธารณะที่ตรวจพบ : ${pub:-ตรวจไม่ได้}"
  echo " IP การ์ดแลน          : ${nic:-ไม่มี}"
  echo "---------------------------------------------------------"
  echo " 1) auto  ตรวจหา IP สาธารณะเองทุกครั้งที่เปิด (แนะนำ)"
  echo " 2) ใช้ ${pub:-IP สาธารณะ}"
  echo " 3) 127.0.0.1 (เล่นบนเครื่องนี้เท่านั้น)"
  echo " 4) พิมพ์ IP เอง"
  read -r -p "เลือก [1-4] (Enter = 1): " c
  case "${c:-1}" in
    1) new=auto ;; 2) new=$pub ;; 3) new=127.0.0.1 ;;
    4) read -r -p "IP: " new ;; *) echo "ยกเลิก"; exit 1 ;;
  esac
fi
if [ "$new" != auto ] && ! python3 -c "import ipaddress,sys; ipaddress.IPv4Address(sys.argv[1])" "$new" 2>/dev/null; then
  echo "IP ไม่ถูกต้อง: $new"; exit 1; fi
if grep -q '^FH_PUBLIC_IP=' "$ENV"; then sed -i "s/^FH_PUBLIC_IP=.*/FH_PUBLIC_IP=$new/" "$ENV"; else echo "FH_PUBLIC_IP=$new" >> "$ENV"; fi
python3 "$ROOT/scripts/configure.py" | tail -n 2
if [ -f "$ROOT/run/GameServer.pid" ] && kill -0 "$(cat "$ROOT/run/GameServer.pid")" 2>/dev/null; then
  echo "กำลังรีสตาร์ทเซิร์ฟเวอร์..."; bash "$ROOT/scripts/famhawaii.sh" restart
fi
echo "เสร็จแล้ว  ฝั่งผู้เล่น: ดับเบิลคลิก FamHawaii_SetIP.bat ในโฟลเดอร์เกม แล้วใส่ IP เดียวกัน (พอร์ต ${FH_LOGIN_PORT:-4001})"
echo "อย่าลืมเปิดไฟร์วอลล์พอร์ต TCP 4001 4101 4111 4121 4131 8080"

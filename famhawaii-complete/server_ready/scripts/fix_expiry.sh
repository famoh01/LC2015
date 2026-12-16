#!/usr/bin/env bash
# Fam Hawaii - กันไอเท็ม/ฉายาหายตอนเข้าเกม
# ชุดแต่ง (costume) และฉายาแบบมีเวลา ถ้าถูกใส่ลง DB โดยไม่มีวันหมดอายุ (a_used<=0 / a_endtime<=0)
# เซิร์ฟเวอร์จะถือว่า "หมดอายุ" แล้วลบทิ้งทันทีที่ล็อกอิน (log: CLOTHES EXPIRE / TITLE EXPIRED)
# สคริปต์นี้ตั้งของที่ไม่มีวันหมดอายุให้เป็นถาวร (2033) ไม่แตะของที่มีวันหมดอายุจริงอยู่แล้ว
# famhawaii.sh start เรียกให้อัตโนมัติก่อนเปิด GameServer
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
set -a; . "$ROOT/config/famhawaii.env"; set +a
C="$FH_DB_CHAR"; D="$FH_DB_DATA"; P=2000000000
TIMED="(SELECT a_index FROM \`$D\`.t_item WHERE (a_flag & ((1<<16)|(1<<26))) <> 0)"
q=""
for t in 0 1 2 3 4 5 6 7 8 9; do
  for s in 0 1 2 3 4; do
    q+="UPDATE \`$C\`.t_inven0$t SET a_used$s=$P WHERE a_item_idx$s IN $TIMED AND a_used$s<=0;"
  done
  q+="UPDATE \`$C\`.t_stash0$t SET a_used=$P WHERE a_item_idx IN $TIMED AND a_used<=0;"
done
q+="UPDATE \`$C\`.t_wear_inven SET a_used=$P WHERE a_item_idx IN $TIMED AND a_used<=0;"
q+="UPDATE \`$C\`.t_titlelist SET a_endtime=$P WHERE a_endtime<=0;"
MYSQL_PWD="$FH_DB_PASSWORD" mysql -h "$FH_DB_HOST" -u "$FH_DB_USER" -e "$q" && echo "  expiry fix OK"

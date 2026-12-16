#!/usr/bin/env bash
# เติมแคช:  scripts/add_cash.sh <ไอดี> <จำนวน>      (ใส่ติดลบเพื่อหักแคช)
# ดูยอด:    scripts/add_cash.sh <ไอดี>
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
set -a; . "$ROOT/config/famhawaii.env"; set +a
id=${1:-}; amt=${2:-}
[[ "$id" =~ ^[A-Za-z0-9_]{3,20}$ ]] || { echo "ใช้: $0 <ไอดี> [จำนวน]"; exit 1; }
M() { MYSQL_PWD="$FH_DB_PASSWORD" mysql -h "$FH_DB_HOST" -u "$FH_DB_USER" -N -B "$FH_DB_AUTH" -e "$1"; }
M "CREATE TABLE IF NOT EXISTS fh_cash (a_user_index INT UNSIGNED NOT NULL PRIMARY KEY, a_idname VARCHAR(64) NOT NULL DEFAULT '', a_cash INT NOT NULL DEFAULT 0, a_updated TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP, KEY(a_idname));
   CREATE TABLE IF NOT EXISTS fh_cash_log (a_index INT UNSIGNED AUTO_INCREMENT PRIMARY KEY, a_user_index INT UNSIGNED NOT NULL, a_change INT NOT NULL, a_balance INT NOT NULL, a_reason VARCHAR(255) NOT NULL DEFAULT '', a_date DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP)"
uidx=$(M "SELECT a_index FROM bg_user WHERE a_idname='$id'")
[ -n "$uidx" ] || { echo "ไม่พบไอดี $id"; exit 1; }
if [ -n "$amt" ]; then
  [[ "$amt" =~ ^-?[0-9]{1,9}$ ]] || { echo "จำนวนต้องเป็นตัวเลข"; exit 1; }
  M "INSERT INTO fh_cash (a_user_index,a_idname,a_cash) VALUES ($uidx,'$id',GREATEST($amt,0)) ON DUPLICATE KEY UPDATE a_cash=GREATEST(a_cash+($amt),0);
     INSERT INTO fh_cash_log (a_user_index,a_change,a_balance,a_reason) SELECT $uidx,$amt,a_cash,'add_cash.sh' FROM fh_cash WHERE a_user_index=$uidx"
fi
echo "ไอดี $id  ยอดแคชคงเหลือ: $(M "SELECT IFNULL((SELECT a_cash FROM fh_cash WHERE a_user_index=$uidx),0)")"
echo "(ในเกมกดปิด-เปิดช็อปใหม่เพื่ออัปเดตยอด)"

#!/usr/bin/env bash
# =============================================================================
# LC2015 TH2018 — ติดตั้งเซิร์ฟเวอร์บน VPS (Ubuntu 24.04)
# สูตรนี้พิสูจน์แล้วบน GitHub runner (ล็อกอิน + เข้าเกมจริง) ดู run-server-playtest
# ใช้:  sudo bash install_vps.sh [--ip x.x.x.x] [--admin ชื่อไอดีแอดมิน]
#   ไม่ใส่ --ip   -> สคริปต์ตรวจหา IP สาธารณะให้เอง
#   ไม่ใส่ --admin -> ถามตอนติดตั้ง (รหัสผ่านถามแยก ไม่บันทึกที่ไหน)
# รันเสร็จจะเปิดเซิร์ฟเวอร์ + สร้าง systemd service ชื่อ lc2015 ให้อัตโนมัติ
# =============================================================================
set -euo pipefail

IP_ARG=""; ADMIN_ID=""
while [ $# -gt 0 ]; do
  case "$1" in
    --ip) IP_ARG="${2:-}"; shift 2;;
    --admin) ADMIN_ID="${2:-}"; shift 2;;
    *) echo "ไม่รู้จักตัวเลือก: $1"; exit 1;;
  esac
done

[ "$(id -u)" = "0" ] || { echo "ต้องรันด้วย sudo/root: sudo bash install_vps.sh ..."; exit 1; }

ROOT_DIR=/opt/lc2015
SRV_DIR=$ROOT_DIR/server
LOG=$ROOT_DIR/install.log
mkdir -p "$SRV_DIR"
exec > >(tee -a "$LOG") 2>&1
echo "================ LC2015 TH2018 VPS install $(date) ================"

# ---------- หา IP สาธารณะ ----------
detect_ip() {
  local ip=""
  ip=$(curl -s --max-time 10 https://api.ipify.org 2>/dev/null || true)
  [ -z "$ip" ] && ip=$(hostname -I 2>/dev/null | awk '{print $1}')
  echo "$ip"
}
PUB_IP="${IP_ARG:-$(detect_ip)}"
if ! python3 -c "import ipaddress,sys; ipaddress.IPv4Address(sys.argv[1])" "$PUB_IP" 2>/dev/null; then
  read -r -p "ตรวจ IP อัตโนมัติไม่ได้/ไม่ถูกต้อง — พิมพ์ IP สาธารณะของเครื่องนี้: " PUB_IP
  python3 -c "import ipaddress,sys; ipaddress.IPv4Address(sys.argv[1])" "$PUB_IP" || { echo "IP ไม่ถูกต้อง: $PUB_IP"; exit 1; }
fi
echo "$PUB_IP" > "$ROOT_DIR/public_ip.txt"
echo "Public IP = $PUB_IP"

# ---------- [1/7] packages ----------
echo "== [1/7] ติดตั้ง packages =="
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq
apt-get install -y -qq mariadb-server unixodbc curl unzip xz-utils python3 ufw | tail -3

# ---------- [2/7] server package (GitHub Release ของ famoh01/LC-) ----------
echo "== [2/7] ดาวน์โหลดเซิร์ฟเวอร์ (th2018-server-playable-v1) =="
cd "$SRV_DIR"
ASSET_ID=$(curl -s "https://api.github.com/repos/famoh01/LC-/releases/tags/th2018-server-playable-v1" | python3 -c "import sys,json; d=json.load(sys.stdin); print([a['id'] for a in d['assets'] if a['name'].endswith('.zip')][0])")
echo "asset id=$ASSET_ID"
curl -fsSL --retry 3 -H "Accept: application/octet-stream" "https://api.github.com/repos/famoh01/LC-/releases/assets/$ASSET_ID" -o srv.zip
SZ=$(stat -c%s srv.zip); echo "size=$SZ (expected 104787499)"
[ "$SZ" = "104787499" ] || { echo "ไฟล์เซิร์ฟเวอร์ไม่สมบูรณ์ (size=$SZ)"; exit 1; }
rm -rf pkg
unzip -q -o srv.zip -d pkg && chmod -R +x pkg
P=$(dirname "$(find pkg -maxdepth 3 -name start_all.sh | head -1)")
P=$(cd "$P" && pwd -P)
echo "P=$P" | tee "$ROOT_DIR/server_path.txt"
rm -f srv.zip

# ---------- [3/7] MariaDB: ตั้งค่า + datadir ใหม่ (เฉพาะเครื่องเปล่า) ----------
echo "== [3/7] MariaDB =="
printf '[mysqld]\nlower_case_table_names=1\nbind-address=127.0.0.1\nmax_connections=300\n' > /etc/mysql/mariadb.conf.d/99-lc2015.cnf
systemctl stop mariadb 2>/dev/null || service mariadb stop 2>/dev/null || true
sleep 2
if [ -d /var/lib/mysql/mysql ]; then
  echo "พบฐานข้อมูลเดิม — ข้ามการล้าง datadir (import ด้านล่างจะทับฐาน lc_* ให้)"
else
  mkdir -p /etc/apparmor.d/disable
  ln -sf /etc/apparmor.d/usr.sbin.mariadbd /etc/apparmor.d/disable/ 2>/dev/null || true
  apparmor_parser -R /etc/apparmor.d/usr.sbin.mariadbd 2>/dev/null || true
  find /var/lib/mysql -mindepth 1 -delete 2>/dev/null || true
  mkdir -p /var/lib/mysql /run/mysqld
  chown -R mysql:mysql /var/lib/mysql /run/mysqld
  mariadb-install-db --user=mysql --datadir=/var/lib/mysql --auth-root-authentication-method=normal | tail -2
fi
systemctl start mariadb 2>/dev/null || service mariadb start
for i in $(seq 1 45); do mysqladmin ping >/dev/null 2>&1 && break; sleep 2; done
mysqladmin ping

# ---------- [4/7] import ฐานข้อมูล ----------
echo "== [4/7] นำเข้าฐานข้อมูล =="
cd "$P/db" && ls -la
mysql <<'SQL'
DROP DATABASE IF EXISTS lc_auth; CREATE DATABASE lc_auth DEFAULT CHARACTER SET utf8;
DROP DATABASE IF EXISTS lc_data; CREATE DATABASE lc_data DEFAULT CHARACTER SET utf8;
DROP DATABASE IF EXISTS lc_db;   CREATE DATABASE lc_db   DEFAULT CHARACTER SET utf8;
CREATE USER IF NOT EXISTS 'lc'@'localhost' IDENTIFIED BY 'lc1234';
CREATE USER IF NOT EXISTS 'lc'@'127.0.0.1' IDENTIFIED BY 'lc1234';
GRANT ALL PRIVILEGES ON lc_auth.* TO 'lc'@'localhost';
GRANT ALL PRIVILEGES ON lc_data.* TO 'lc'@'localhost';
GRANT ALL PRIVILEGES ON lc_db.*   TO 'lc'@'localhost';
GRANT ALL PRIVILEGES ON lc_auth.* TO 'lc'@'127.0.0.1';
GRANT ALL PRIVILEGES ON lc_data.* TO 'lc'@'127.0.0.1';
GRANT ALL PRIVILEGES ON lc_db.*   TO 'lc'@'127.0.0.1';
FLUSH PRIVILEGES;
SQL
mysql --default-character-set=utf8mb4 lc_auth < newproject_db_auth.sql > "$ROOT_DIR/import.log" 2>&1; echo "auth rc=$?"
mysql --default-character-set=utf8mb4 lc_db < newproject_db.sql >> "$ROOT_DIR/import.log" 2>&1; echo "db rc=$?"
mysql --default-character-set=utf8mb4 lc_db < newproject_db-t_lcball.sql >> "$ROOT_DIR/import.log" 2>&1; echo "lcball rc=$?"
[ -f 01_data.sql ] || xz -dk 01_data.sql.xz
mysql --default-character-set=utf8mb4 lc_data < 01_data.sql >> "$ROOT_DIR/import.log" 2>&1; echo "data rc=$?"
tail -6 "$ROOT_DIR/import.log"

# ---------- [5/7] คอลัมน์ a_* + case views + log.xml ----------
echo "== [5/7] ปรับ schema ให้ตรงกับเซิร์ฟเวอร์ =="
mysql lc_auth -e "ALTER TABLE bg_user ADD COLUMN a_index INT NULL, ADD COLUMN a_idname VARCHAR(64) NULL, ADD COLUMN a_passwd VARCHAR(64) NULL, ADD COLUMN a_gametype VARCHAR(8) NULL, ADD COLUMN a_specialsw INT DEFAULT 0, ADD COLUMN a_special INT DEFAULT 0, ADD COLUMN a_stash_password VARCHAR(64) NULL, ADD COLUMN a_cid VARCHAR(13) NULL;"
strings -n 3 "$P/ServerRelease/Gameserver/GameServer" | grep -E '^t_[A-Za-z0-9_]+$' | sort -u > /tmp/want.txt
mysql -N -e "select table_schema, table_name from information_schema.tables where table_schema in ('lc_db','lc_data','lc_auth')" > /tmp/have.txt
: > /tmp/alias.sql
while read -r w; do
  lw=$(echo "$w" | tr 'A-Z' 'a-z')
  [ "$w" = "$lw" ] && continue
  db=$(awk -v t="$lw" -F'\t' '$2==t{print $1; exit}' /tmp/have.txt)
  [ -z "$db" ] && continue
  awk -v t="$w" -F'\t' '$2==t{f=1} END{exit !f}' /tmp/have.txt && continue
  echo "CREATE OR REPLACE VIEW \`$w\` AS SELECT * FROM \`$lw\`;" >> /tmp/alias.sql
done < /tmp/want.txt
echo "alias views: $(wc -l < /tmp/alias.sql)"
for db in lc_db lc_data lc_auth; do mysql "$db" < /tmp/alias.sql 2>> "$ROOT_DIR/alias.err" || true; done
cd "$P/ServerRelease"
for d in */; do if [ -f "$d/log.xml" ]; then sed -i 's/DailyRollingFileAppender/FileAppender/g' "$d/log.xml"; fi; done
if [ -f Gameserver/log.xml ]; then cp -f Gameserver/log.xml ./log.xml; fi

# ---------- [6/7] บัญชีแอดมิน + ลบบัญชีทดสอบ ----------
echo "== [6/7] บัญชีผู้ดูแล =="
if [ -z "$ADMIN_ID" ]; then
  read -r -p "ชื่อไอดีแอดมิน (Enter = admin): " ADMIN_ID
  ADMIN_ID="${ADMIN_ID:-admin}"
fi
[[ "$ADMIN_ID" =~ ^[A-Za-z0-9_]{3,20}$ ]] || { echo "ไอดีไม่ถูกต้อง (3-20 ตัว อักษร/ตัวเลข/_ เท่านั้น)"; exit 1; }
read -r -s -p "รหัสผ่านแอดมิน: " PW1; echo
read -r -s -p "พิมพ์รหัสผ่านอีกครั้ง: " PW2; echo
[ "$PW1" = "$PW2" ] || { echo "รหัสผ่านไม่ตรงกัน"; exit 1; }
PW_RE='^[A-Za-z0-9_.!@#$%^&*+=-]{4,32}$'
[[ "$PW1" =~ $PW_RE ]] || { echo "รหัสผ่านต้อง 4-32 ตัว และห้ามมีเครื่องหมายคำพูด/ฟันหนู"; exit 1; }
[ "${#PW1}" -lt 8 ] && echo "คำเตือน: รหัสสั้นกว่า 8 ตัว แนะนำให้ยาวกว่านี้"
mysql lc_auth -e "INSERT INTO bg_user (user_id,passwd,active_time,create_date) VALUES ('$ADMIN_ID','$PW1',NOW(),NOW()) ON DUPLICATE KEY UPDATE passwd='$PW1', active_time=NOW();"
# sync คอลัมน์ a_* ให้ตรงสูตรที่เทสต์แล้ว
mysql lc_auth -e "UPDATE bg_user SET a_idname=user_id, a_passwd=passwd, a_gametype='LC', a_index=user_code, a_specialsw=0, a_special=0, a_stash_password='0000000', a_cid='0000000' WHERE a_idname IS NULL OR a_idname='';"
mysql lc_auth -e "UPDATE bg_user SET a_gametype='LC', a_stash_password='0000000', a_cid='0000000' WHERE a_idname='$ADMIN_ID';"
unset PW1 PW2
mysql -N -e "select a_index,a_idname,a_gametype from bg_user where a_idname='$ADMIN_ID'" lc_auth
if mysql -N lc_auth -e "SELECT COUNT(*) FROM bg_user WHERE user_id='test'" | grep -q '^1$'; then
  read -r -p "พบบัญชีทดสอบ 'test' — ลบทิ้งเลยไหม? [Y/n]: " ANS
  case "${ANS:-Y}" in
    [Yy]*|"") mysql lc_auth -e "DELETE FROM bg_user WHERE user_id='test'"; echo "ลบบัญชี test แล้ว";;
    *) echo "เก็บ test ไว้ — อย่าลืมเปลี่ยนรหัส/ลบเองภายหลัง!";;
  esac
fi

# ---------- ตั้ง IP สาธารณะใน config เซิร์ฟเวอร์ ----------
echo "== ตั้งค่า IP $PUB_IP ในตัวเซิร์ฟเวอร์ (EX_IP/IP ของ Connector/Login/Game) =="
grep -rn '127\.0\.0\.1' "$P/ServerRelease" --include='newStobm.bin' --include='*.xml' --include='*.ini' --include='*.cfg' --include='*.conf' 2>/dev/null | head -40 || true
find "$P/ServerRelease" \( -name 'newStobm.bin' -o -name '*.xml' -o -name '*.ini' -o -name '*.cfg' -o -name '*.conf' \) -print0 | while IFS= read -r -d '' f; do
  cp -n "$f" "$f.bak" 2>/dev/null || true
  sed -i -E "s/^((EX_IP|IP|ServerIP|LoginIP|SvIP)[^=]*=\")?127\.0\.0\.1(\")?/\1$PUB_IP\2/I" "$f"
  sed -i -E "s/^((EX_IP|IP|ServerIP|LoginIP|SvIP)[^=]*=\")?localhost(\")?/\1$PUB_IP\2/I" "$f"
done
echo "--- หลังแก้ (บรรทัด EX_IP/IP) ---"
grep -rhn -E '^(EX_IP|IP|ServerIP|LoginIP|SvIP)' "$P/ServerRelease" --include='newStobm.bin' 2>/dev/null | head -20 || true

# ---------- [7/7] systemd + firewall + เปิดเซิร์ฟเวอร์ ----------
echo "== [7/7] เปิดเซิร์ฟเวอร์ (systemd: lc2015) =="
cat > /etc/systemd/system/lc2015.service <<UNIT
[Unit]
Description=LC2015 TH2018 Game Server
After=network.target mariadb.service
Wants=mariadb.service

[Service]
Type=oneshot
RemainAfterExit=yes
WorkingDirectory=$P
ExecStart=/bin/bash $P/start_all.sh
TimeoutStartSec=600

[Install]
WantedBy=multi-user.target
UNIT
ufw allow 22/tcp >/dev/null 2>&1 || true
for port in 4001 4101 4111 4121 4131 8080; do ufw allow $port/tcp >/dev/null 2>&1 || true; done
ufw --force enable >/dev/null 2>&1 || true
systemctl daemon-reload
systemctl enable lc2015 >/dev/null 2>&1 || true
cd "$P"
timeout 240 bash start_all.sh > "$ROOT_DIR/start.log" 2>&1 < /dev/null || echo "start_all rc=$? (ตรวจ log ด้านล่าง)"
for i in $(seq 1 30); do
  if ss -lntn 2>/dev/null | grep -q ':4101'; then echo "4101 up"; break; fi
  sleep 10
done
ss -lntp 2>/dev/null | grep -E ':(4001|4101|4111|4121|4131)\b' || true
tail -25 "$ROOT_DIR/start.log" || true

echo ""
echo "================ ติดตั้งเสร็จ ================"
echo " Public IP : $PUB_IP"
echo " แอดมิน    : $ADMIN_ID (รหัสผ่านตามที่ตั้งตอนติดตั้ง)"
echo " เซิร์ฟเวอร์อยู่ที่: $P"
echo " ขั้นต่อไป:"
echo "   1) bash vps-deploy/make_client_pack.sh --ip $PUB_IP"
echo "   2) bash vps-deploy/check_vps.sh"
echo "   3) แจกไฟล์ LC2015_TH2018_Client.zip ให้ผู้เล่น"
echo " log ติดตั้ง: $LOG"

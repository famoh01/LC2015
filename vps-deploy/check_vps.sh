#!/usr/bin/env bash
# เช็คสถานะเซิร์ฟเวอร์ (อ่านอย่างเดียว ปลอดภัย):  bash check_vps.sh
set +e
ROOT_DIR=/opt/lc2015
P=$(sed 's/^P=//' "$ROOT_DIR/server_path.txt" 2>/dev/null || true)
echo "===== LC2015 VPS health check $(date) ====="
echo "--- systemd lc2015 ---"
systemctl status lc2015 --no-pager 2>/dev/null | head -12 || echo "(ไม่มี systemd unit lc2015 — เซิร์ฟเวอร์อาจยังไม่ได้ติดตั้งด้วย install_vps.sh)"
echo "--- ports (4001 login / 4101+4101+10k game) ---"
ss -lntp 2>/dev/null | grep -E ':(4001|4101|4111|4121|4131|8080)\b' || echo "ไม่พบพอร์ตเกม LISTEN เลย"
echo "--- processes ---"
ps aux | grep -E 'LoginServer|GameServer|Connector|Messenger|Helper|SubHelper' | grep -v grep | awk '{print $2, $11, $12}' | head -12
echo "--- MariaDB ---"
systemctl is-active mariadb 2>/dev/null || service mariadb status 2>/dev/null | head -3
sudo mysql -N -e "SELECT 'users', COUNT(*) FROM bg_user UNION ALL SELECT 'chars', COUNT(*) FROM lc_db.t_characters" lc_auth 2>/dev/null || echo "(query ไม่ผ่าน — ตรวจ MariaDB)"
echo "--- LOGIN REQ ล่าสุดใน GameServer log ---"
[ -n "$P" ] && sudo tail -n 400 "$P"/ServerRelease/Gameserver/LogFiles/*.log 2>/dev/null | grep -iE 'LOGIN REQ' | tail -5
echo "--- disk / RAM ---"
df -h /opt 2>/dev/null | tail -1
free -h | sed -n '1,2p'
echo "===== จบการเช็ค ====="

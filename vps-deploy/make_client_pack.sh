#!/usr/bin/env bash
# =============================================================================
# สร้างไฟล์เกมแจกผู้เล่น (ชุดเดียวกับที่เทสต์เข้าเกมสำเร็จบน runner)
# ใช้:  bash make_client_pack.sh --ip x.x.x.x [--out /path/to/folder]
#   ต้องรันจากภายในโฟลเดอร์ vps-deploy ของ repo LC2015 (ใช้ overlay ใน famhawaii-complete)
# ผลลัพธ์: LC2015_TH2018_Client.zip (แตกแล้วดับเบิลคลิก Start-Game.bat เล่นได้เลย)
# =============================================================================
set -euo pipefail

IP_ARG=""; OUT_DIR="$HOME"
while [ $# -gt 0 ]; do
  case "$1" in
    --ip) IP_ARG="${2:-}"; shift 2;;
    --out) OUT_DIR="${2:-$HOME}"; shift 2;;
    *) echo "ไม่รู้จักตัวเลือก: $1"; exit 1;;
  esac
done
[ "$(id -u)" = "0" ] || { echo "ต้องรันด้วย sudo/root: sudo bash make_client_pack.sh --ip x.x.x.x"; exit 1; }

KIT_DIR=$(cd "$(dirname "$0")" && pwd)
REPO_ROOT=$(dirname "$KIT_DIR")
[ -d "$REPO_ROOT/famhawaii-complete/client_overlay_fixed" ] || { echo "ไม่พบ famhawaii-complete/client_overlay_fixed — รันจากในโฟลเดอร์ vps-deploy ของ repo LC2015"; exit 1; }

PUB_IP="${IP_ARG:-$(cat /opt/lc2015/public_ip.txt 2>/dev/null || true)}"
[ -n "$PUB_IP" ] || PUB_IP=$(curl -s --max-time 10 https://api.ipify.org 2>/dev/null || hostname -I | awk '{print $1}')
python3 -c "import ipaddress,sys; ipaddress.IPv4Address(sys.argv[1])" "$PUB_IP" || { echo "IP ไม่ถูกต้อง: $PUB_IP (ใส่ --ip x.x.x.x)"; exit 1; }
echo "Public IP = $PUB_IP"

dl_asset() { # repo tag assetname outfile expected_size expected_md5
  local repo=$1 tag=$2 name=$3 out=$4 esz=$5 emd5=$6
  local aid
  aid=$(curl -s "https://api.github.com/repos/$repo/releases/tags/$tag" | python3 -c "import sys,json; d=json.load(sys.stdin); print([a['id'] for a in d['assets'] if a['name']==sys.argv[1]][0])" "$name")
  curl -fsSL --retry 3 -H "Accept: application/octet-stream" "https://api.github.com/repos/$repo/releases/assets/$aid" -o "$out"
  local sz md5
  sz=$(stat -c%s "$out"); md5=$(md5sum "$out" | cut -d' ' -f1)
  echo "$name size=$sz md5=$md5"
  [ "$sz" = "$esz" ] || { echo "ไฟล์ $name ขนาดไม่ตรง (ได้ $sz คาด $esz)"; exit 1; }
  if [ -n "$emd5" ] && [ "$emd5" != "00000000000000000000000000000000" ]; then
    [ "$md5" = "$emd5" ] || { echo "ไฟล์ $name md5 ไม่ตรง"; exit 1; }
  fi
}

WORK=$(mktemp -d /tmp/lcclient.XXXXXX)
echo "WORK=$WORK"
trap 'echo "workdir: $WORK (ลบเองได้หลังเสร็จ)"' EXIT
mkdir -p "$WORK/cl" "$WORK/az" "$OUT_DIR"

echo "== ดาวน์โหลดไฟล์เกมจาก cache (release drive-cache-v1) =="
dl_asset famoh01/LC2015 drive-cache-v1 A.zip "$WORK/A.zip" 554364253 f5e9fce8ad76fb99c6aa7a486ae3fed4
# parts ไม่มี md5 แยก — เช็คขนาดรายชิ้น แล้วตรวจ md5 รวมหลังต่อไฟล์
dl_asset famoh01/LC2015 drive-cache-v1 C.zip.part-00 "$WORK/C.zip.part-00" 1142947840 ""
dl_asset famoh01/LC2015 drive-cache-v1 C.zip.part-01 "$WORK/C.zip.part-01" 1042556337 ""
cat "$WORK"/C.zip.part-* > "$WORK/C.zip"
SZ=$(stat -c%s "$WORK/C.zip"); MD5=$(md5sum "$WORK/C.zip" | cut -d' ' -f1)
echo "C.zip (ต่อจาก parts) size=$SZ md5=$MD5"
[ "$SZ" = "2185504177" ] && [ "$MD5" = "9592ac5ad2a48effdf2cfd7d79c12671" ] || { echo "C.zip ต่อไฟล์ไม่สมบูรณ์"; exit 1; }

echo "== แตกไฟล์เกม + ทับ overlay/BinData/ClientFix (สูตรเดียวกับ playtest) =="
cd "$WORK/cl" && unzip -q -o "$WORK/C.zip"
unzip -q -o "$WORK/A.zip" 'LastChaos_EP4_Workspace/Export/FamHawaii_PLAYABLE_overlay_BinData.zip' 'cl/FamHawaii_TH2018_ClientFix.zip' -d "$WORK/az"
unzip -q -o "$WORK/az/LastChaos_EP4_Workspace/Export/FamHawaii_PLAYABLE_overlay_BinData.zip"
CG=""
for cand in "$WORK/cl/FamHawaii_Complete_TH2018/client_game" "$WORK/cl/client_game"; do
  if [ -f "$cand/Bin/Nksp.exe" ]; then CG="$cand"; break; fi
done
if [ -z "$CG" ]; then CG=$(dirname "$(dirname "$(find "$WORK/cl" -name Nksp.exe -path '*/Bin/*' 2>/dev/null | head -1)")"); fi
if [ -z "$CG" ] || [ "$CG" = "." ] || [ "$CG" = "/" ]; then CG="$WORK/cl/FamHawaii_Complete_TH2018/client_game"; fi
echo "CG=$CG"
for cand in "$WORK/cl/client_game" "$WORK/cl"; do
  if [ -d "$cand/Bin" ]; then mkdir -p "$CG/Bin"; cp -a "$cand/Bin/." "$CG/Bin/"; fi
  if [ -d "$cand/Data" ]; then mkdir -p "$CG/Data"; cp -a "$cand/Data/." "$CG/Data/"; fi
  if [ -d "$cand/Local" ]; then mkdir -p "$CG/Local"; cp -a "$cand/Local/." "$CG/Local/"; fi
  if [ -f "$cand/sl.dta" ]; then cp -a "$cand/sl.dta" "$CG/sl.dta"; fi
done
cd "$CG"
unzip -q -o "$WORK/az/cl/FamHawaii_TH2018_ClientFix.zip"
if [ -d "$CG/Data/etc" ]; then mv -f "$CG/Data/etc/GfxAPI.txt" "$CG/Data/Etc/" 2>/dev/null; rmdir "$CG/Data/etc" 2>/dev/null; fi
rm -f "$CG/Data/option_th.lod" "$CG/Data/rareoption_th.lod"
cp -a "$REPO_ROOT/famhawaii-complete/client_overlay_fixed/." "$CG/"
mkdir -p "$CG/Data/Etc"
unzip -p -o "$WORK/az/cl/FamHawaii_TH2018_ClientFix.zip" 'Data/Etc/ps.dat' > "$CG/Data/Etc/ps.dat"
[ -f "$CG/Bin/Nksp.exe" ] || { echo "ไม่พบ Bin/Nksp.exe ในไฟล์เกมที่ประกอบ"; exit 1; }

echo "== ใส่ IP เซิร์ฟเวอร์ ($PUB_IP:4001) ลง sl.dta =="
cat > "$WORK/make_sl.py" <<'EOP'
import struct, sys
ip, port, out = sys.argv[1], sys.argv[2], sys.argv[3]
line = ("FamHawaii " + ip + " " + port + " 1000 0").encode("ascii")
o = bytearray()
o += b"\x00" * 6
o += struct.pack("<i", 0)
o += b"\x00"
o += struct.pack("<i", 1)
o += struct.pack("<i", len(line) + 1)
k = 0
for ch in line:
    d = (ch + k) & 0xFF
    o.append(d)
    k = d
open(out, "wb").write(o)
print("wrote", out, len(o), "bytes ->", line.decode())
EOP
mkdir -p "$CG/Bin"
python3 "$WORK/make_sl.py" "$PUB_IP" 4001 "$CG/sl.dta"
python3 "$WORK/make_sl.py" "$PUB_IP" 4001 "$CG/Bin/sl.dta"

echo "== แพ็ก zip แจกผู้เล่น =="
OUT_ZIP="$OUT_DIR/LC2015_TH2018_Client.zip"
python3 - "$CG" "$OUT_ZIP" <<'EOP'
import os, sys, zipfile
src, dst = sys.argv[1], sys.argv[2]
root_name = "client_game"
with zipfile.ZipFile(dst, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=1) as z:
    for dirpath, dirs, files in os.walk(src):
        dirs.sort()
        for fn in sorted(files):
            full = os.path.join(dirpath, fn)
            arc = os.path.join(root_name, os.path.relpath(full, src))
            z.write(full, arc)
print("zip:", dst)
EOP
ls -la "$OUT_ZIP"
sha256sum "$OUT_ZIP"
SZ=$(stat -c%s "$OUT_ZIP")
echo ""
echo "================ เสร็จ ================"
echo "ไฟล์แจกผู้เล่น: $OUT_ZIP ($SZ bytes)"
echo "วิธีเล่น: แตก zip แล้วดับเบิลคลิก Start-Game.bat"
echo "ถ้าเกมเปิดไม่ขึ้นครั้งแรก: ลง VC++ Redistributable x86 (vc_redist.x86.exe) ครั้งเดียว"
echo "IP ในไฟล์เกม: $PUB_IP:4001 (เปลี่ยน IP ทีหลังต้องสร้างไฟล์แจกใหม่ด้วยสคริปต์นี้)"

#!/usr/bin/env python3
# FamHawaii TH2018 complete-set checker
#   python3 tools/check_complete.py            ตรวจไฟล์ในชุดนี้เทียบ MANIFEST.json + โครงสร้างไฟล์เฉพาะ
#   python3 tools/check_complete.py --github   ตรวจเพิ่มว่าไฟล์ที่อ้าง GitHub famoh01/LC- ตรง blob sha1 ใน tree จริง
import hashlib, json, re, struct, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PASS = FAIL = 0
fails = []

def ok(cond, label):
    global PASS, FAIL
    if cond:
        PASS += 1
        print("  PASS", label)
    else:
        FAIL += 1
        fails.append(label)
        print("  FAIL", label)

def sha256(b): return hashlib.sha256(b).hexdigest()
def blobsha(b): return hashlib.sha1(b"blob " + str(len(b)).encode() + b"\x00" + b).hexdigest()

man = json.loads((ROOT / "MANIFEST.json").read_text(encoding="utf8"))
print("== 1) ไฟล์ใน MANIFEST ==")
for e in man["files"]:
    p = ROOT / e["path"]
    if not p.exists():
        ok(False, f"{e['path']} (ไม่มีไฟล์)")
        continue
    b = p.read_bytes()
    ok(len(b) == e["size"] and sha256(b) == e["sha256"], f"{e['path']} ({len(b)} B)")

print("== 2) itemAll.lod ==")
for rel in ["client_overlay_fixed/Data/itemAll.lod", "client_overlay_fixed/Data/itemALL_th.lod"]:
    b = (ROOT / rel).read_bytes()
    n = struct.unpack("<i", b[:4])[0]
    ok(n == 11190 and len(b) == 4 + 449 * n, f"{rel}: count={n}, size={len(b)}")
a = (ROOT / "client_overlay_fixed/Data/itemAll.lod").read_bytes()
b2 = (ROOT / "client_overlay_fixed/Data/itemALL_th.lod").read_bytes()
ok(sha256(a) == sha256(b2), "itemAll.lod == itemALL_th.lod ทุกไบต์")

print("== 3) ps.dat (ตัวของ PLAYABLE เอง) ==")
SEED = b';!k.az"MAEjhgasbube18340-fZ,;asAOJM.joqwAsefFsFjd'
def psdec(d):
    n = struct.unpack("<i", d[:4])[0]; s = d[4:4 + n]; o = bytearray()
    for i in range(n):
        sh = 8 - ((n - i) % 8 + 1); v = s[i] ^ SEED[(n + 23 * i) % 49]
        v = ((v << 16) << sh) & 0xFFFFFFFF
        v = (v & 0x00FF0000) | ((v & 0xFF000000) >> 8); o.append((v >> 16) & 255)
    return bytes(o)
ps = (ROOT / "client_overlay_fixed/Data/Etc/ps.dat").read_bytes()
ok(b"g_iCountry=(INDEX)25" in psdec(ps), "ps.dat decode ได้ + g_iCountry=(INDEX)25 (ต้นฉบับ PLAYABLE ที่ restore-play ใช้จริงจนถึงหน้าสร้างตัวละคร)")
ok(len(ps) == 20394, "ps.dat ขนาด 20394 (ไม่ใช่ตัว 20364 ของ #6 ClientFix ที่ทำไว้สำหรับ exe เก่า)")

print("== 4) sl.dta ==")
def slread(d):
    key = 0; out = bytearray()
    for x in d[18:]:
        out.append((x - key) & 0xFF); key = x
    return bytes(out)
for rel in ["client_overlay_fixed/sl.dta", "client_overlay_fixed/Bin/sl.dta"]:
    d = (ROOT / rel).read_bytes()
    ok(len(d) == 50 and b"FamHawaii 127.0.0.1 4001" in slread(d), f"{rel}: 50 B, ชี้ 127.0.0.1:4001")

print("== 5) deploy/install.sh อ้าง Drive ID ครบและตรงกับ inventory ==")
inst = (ROOT / "deploy/install.sh").read_text(encoding="utf8", errors="replace")
refs = re.findall(r"([A-Za-z0-9_]+\.zip)\|([A-Za-z0-9_-]{20,})", "\n".join(inst.splitlines()[:200]))
inv_ids = {r[1] for r in man["drive_files"]}
ok(len(refs) >= 7, f"install.sh อ้างไฟล์ Drive ทั้งหมด {len(refs)} รายการ")
for name, did in refs:
    ok(did in inv_ids, f"install.sh: {name} id={did[:12]}… ตรง inventory")

print("== 6) สคริปต์จาก zip #1 (ขนาดตรงกับ listing บน GitHub runner) ==")
ok((ROOT / "server_ready/scripts/setup_database.sh").stat().st_size == 3858, "setup_database.sh 3858 B")
ok((ROOT / "server_ready/scripts/create_account.sh").stat().st_size == 1086, "create_account.sh 1086 B")

if "--github" in sys.argv:
    print("== 7) เทียบ GitHub famoh01/LC- (blob sha1) ==")
    def tree(ref):
        out = subprocess.check_output(["gh", "api", f"repos/famoh01/LC-/git/trees/{ref}?recursive=1"], text=True)
        return {e["path"]: e["sha"] for e in json.loads(out)["tree"] if e["type"] == "blob"}
    trees = {"main": tree("main"), "restore": tree("arena/1f7b8050-lc")}
    checked = 0
    for e in man["files"]:
        gp = e.get("github_path")
        if not gp:
            continue
        ref = "restore" if "arena/1f7b8050-lc" in e.get("source", "") else "main"
        data = (ROOT / e["path"]).read_bytes()
        match = trees[ref].get(gp) == blobsha(data)
        if match:
            checked += 1
        ok(match, f"[{ref}] {gp}")
    print(f"  (ตรวจกับ GitHub แล้ว {checked} ไฟล์)")

print(f"\nสรุป: PASS {PASS} / FAIL {FAIL}")
if fails:
    print("จุดที่ไม่ผ่าน:")
    for f in fails:
        print(" -", f)
sys.exit(1 if FAIL else 0)

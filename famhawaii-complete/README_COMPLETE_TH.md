# FamHawaii TH2018 — ชุดสมบูรณ์ (ประกอบจาก Drive + GitHub, 2026-12-16)

ชุดนี้รวมไฟล์ที่กระจัดกระจายใน Google Drive โฟลเดอร์ `LC2018` และ GitHub repo
[`famoh01/LC-`](https://github.com/famoh01/LC-) (branch `main` @ `407d07c4f1` และ branch
restore `arena/1f7b8050-lc` @ `4c282a7c04`) มาเป็นชุดเดียวที่ตรวจแฮชได้ทุกไฟล์
ไฟล์ใหญ่ 2 ตัว (เซิร์ฟเวอร์/ไคลเอนต์อย่างละ ~2.2 GB) ไม่อยู่ใน git ตามข้อจำกัดของ GitHub —
อยู่ใน Drive ตามตารางใน `MANIFEST.json` (มี Drive ID + ขนาดครบทุกไฟล์)

ตรวจซ้ำได้ทุกเมื่อ:

```bash
python3 tools/check_complete.py           # เทียบ MANIFEST + โครงสร้างเฉพาะ (itemAll/ps.dat/sl.dta/install.sh)
python3 tools/check_complete.py --github  # เพิ่ม: เทียบ blob sha1 กับ tree จริงของ famoh01/LC-
```

ผลล่าสุด (2026-12-16): **PASS 114 / FAIL 0** (รวมเทียบ GitHub 36 ไฟล์)

## ในชุดนี้มีอะไร

| ส่วน | ที่มา |
|---|---|
| `deploy/install.sh` | GitHub `LC-` → `deploy/install.sh` (ตัวเดียวกับ Drive `0_install.sh`, blob `488ad036…`) |
| `server_ready/scripts/` | Drive **#3** (online/set_ip/famhawaii/configure.py) ทับ **#2** (fix_expiry/add_cash) + `setup_database.sh`/`create_account.sh`/`configure.sh`/`conf/60-famhawaii.cnf` ที่แคปจาก zip **#1** บน GitHub runner (ขนาดตรง listing เป๊ะ: 3858/1086/137) |
| `server_ready/Billing/` | Drive **#2** (`fh_billing.py`, `newStobm.bin`) |
| `server_ready/sql/` | GitHub handoff SQL 01–03 + Drive **#10** (grant skill points) |
| `client_overlay_fixed/` | Drive **#8** / GitHub `client_overlay/FamHawaii_Client_ALL` **+ ส่วนที่ขาดแล้วเติมให้**: `Data/itemAll.lod` + `itemALL_th.lod` (11,190 ไอเท็ม รวม Night Shadow) + `setItemALL_th.lod` จาก Drive **#7**, `Data/Etc/ps.dat` ต้นฉบับของ PLAYABLE เอง (20,394 B, INDEX 25) จาก restore branch, `sl.dta` สร้างใหม่ตามฟอร์แมต `make_sl_dta` (50 B → `FamHawaii 127.0.0.1 4001`) ทั้งที่ root และ `Bin/` |
| `optional/launcher_th/` | Drive **#5** (ซอร์ส launcher ไทย + patch server html) — ใช้เมื่อทำ Launcher เอง |
| `docs/` | Handoff/TODO จาก GitHub + เอกสารกู้คืนจาก Drive |
| `evidence/` | หลักฐานจาก GitHub runner: listing สคริปต์ใน zip #1, sl.dta ก่อน/หลังแก้, รายงานแตกไฟล์ และภาพหน้าสร้างตัวละครจากรอบ restore-play ล่าสุด |
| `tools/` | `check_complete.py` (ตัวตรวจชุดนี้) + `psdat.py` (อ่าน/แก้ g_iCountry ใน ps.dat) |

## สิ่งที่เคยขาด และรอบนี้เติมแล้ว

1. **#8 Client_ALL ขาด `itemAll.lod`** (ถ้าใช้ #8 เดี่ยว ๆ ตัวละครจะหัวหาย) → เติมจาก #7 ทั้ง `itemAll.lod` และ `itemALL_th.lod` (เนื้อหาเหมือนกันทุกไบต์, 11,190 ไอเท็ม) + `setItemALL_th.lod`
2. **`ps.dat`/`sl.dta` ไม่อยู่ในไฟล์เล็กชุดไหน** → เอา `ps.dat` ต้นฉบับของ PLAYABLE (ที่ restore-play ใช้จริงจน login/สร้างตัวละครได้) และสร้าง `sl.dta` ให้ตรงฟอร์แมตของชุด
3. **สคริปต์เซิร์ฟเวอร์ (`setup_database.sh` ฯลฯ) อยู่เฉพาะใน zip #1** → แคปเนื้อหาจาก diag บน GitHub มาใส่ `server_ready/scripts/` (ขนาดตรงกับ listing ใน zip ทุกไฟล์) รวมสคริปต์ทับซ้อน #2/#3 ให้เป็นชุดเดียว
4. **`install.sh` อ้าง Drive ID ไม่ครบ?** → ตรวจแล้วอ้างครบ 7 ไฟล์และตรงกับ inventory ปัจจุบันทุกตัว รวมถึง PLAYABLE สำรอง (เป็นอีกสำเนาหนึ่งชื่อ/ขนาดเดียวกัน คนละ Drive ID — ทั้งสอง ID อยู่ใน MANIFEST)
5. **zip #6 ต้องไม่ทับ PLAYABLE** (เอกสารใน #8 เตือนไว้) → `ps.dat` ของ #6 เป็นคนละเวอร์ชัน (20,364 B, INDEX 3, ทำไว้สำหรับ exe เก่า) ชุดนี้ใช้ตัวของ PLAYABLE เองและมีเช็คกันไว้ในตัวตรวจ

## ยังอยู่เฉพาะใน Drive / GitHub Releases (ไฟล์ใหญ่)

- Drive `1_FamHawaii_Complete_TH2018.zip` (เซิร์ฟเวอร์, 2,185,504,177 B) — ID ใน MANIFEST
- Drive `4_FamHawaii_Complete_TH2018_PLAYABLE.zip` (ไคลเอนต์, 2,206,435,556 B) — มี 2 ID (ในโฟลเดอร์ LC2018 + สำเนาสาธารณะที่ install.sh ใช้)
- Drive `4b_FamHawaii_Launcher_v2.zip` (Launcher, 53 MB) — ถ้าไม่ใช้ Launcher ให้ใช้ `Start-Game.bat` (`Bin\Nksp.exe fkzktlfgod!`) แทนได้
- ทางเลือกบน GitHub Releases ของ `LC-`: `th2018-server-playable-v1`, `th2018-full-client-server-v1`, `th2018-client-ready-v1`, `th2018-official-client-v1`, `th2018-bundle-v1` (รายละเอียดใน MANIFEST.json)

## วิธีติดตั้ง

**ทาง A — อัตโนมัติ (แนะนำ):** บน VPS Ubuntu 24.04 (แนะนำ 4 คอร์ / RAM 8 GB / SSD 80 GB)

```bash
sudo bash deploy/install.sh --ip <IP> --channels 4 --start-cash 0
```

สคริปต์โหลดไฟล์เลข 1, 2, 3, 4b, 5, 7 จาก Drive ให้เอง (ถ้าโควต้า Drive ติด ให้โหลดเองไปวางที่ `/opt/famhawaii/dl/` ด้วยชื่อเดิม แล้วรันซ้ำด้วย `--skip-download`) เปิดพอร์ตภายนอก 4001/4101/4111/4121/4131/8080 ให้อัตโนมัติ

**ทาง B — ทำเอง:** แตก zip #1 → ทับ `server_ready/` ชุดนี้ → `scripts/fix_expiry.sh` → ตั้ง MariaDB (`conf/60-famhawaii.cnf`: `lower_case_table_names=1`, charset tis620) → `scripts/setup_database.sh --yes` → `scripts/set_ip.sh` → รัน SQL ใน `server_ready/sql/` → `scripts/create_account.sh` → `scripts/famhawaii.sh` รายละเอียดลำดับเต็มอยู่ใน `docs/README_HANDOFF_TH.md`

**ฝั่งผู้เล่น:** แตก PLAYABLE (#4) → ทับด้วย `client_overlay_fixed/` (หรือใช้ Launcher v2) → ลง VC++ redistributable x86 ครั้งเดียว → ดับเบิลคลิก `FamHawaii_SetIP.bat` ใส่ IP เซิร์ฟเวอร์ → เปิดเกม (Launcher `LC.exe` หรือ `Start-Game.bat`)

## หลักฐานว่าชุดนี้รันได้ (จาก GitHub — ไม่ใช่คำกล่าวอ้าง)

workflow `restore-play` บน branch `arena/1f7b8050-lc` ของ `LC-` รันสำเร็จรอบสุดท้าย
(รหัส run `49654702576`, `49653389747`, `49645785631`) โดยแตก zip #1/#4 จริงบน runner:
เซิร์ฟเวอร์ listen 4001/4101, login ด้วย `test` ผ่าน (`LOGIN OK`, GameServer รับ VERSION
`20141219`), ไคลเอนต์เข้าเกมถึงหน้าสร้างตัวละครภาษาไทย — ภาพและ log อยู่ใน `evidence/`
รวม listing สคริปต์ข้างใน zip #1 (`zip_srv_scripts_listing.txt`)

## ข้อควรระวังที่ยังเหลือ (งานตั้งค่าบนเครื่อง ไม่ใช่ไฟล์ขาด)

- บัญชีทดสอบ `test/1234` (มีตัวละคร GM) ต้องลบหรือเปลี่ยนรหัสก่อนเปิดจริง
- รหัสผ่านผู้เล่นยังเก็บแบบ plaintext ใน DB (ข้อจำกัดของซอร์สเดิม — แก้ต้องแก้โค้ดเซิร์ฟเวอร์)
- ชื่อโฟลเดอร์ภาษาไทยใน zip บางตัวเข้ารหัสไม่เป็น UTF-8 — บน Linux ชื่อจะเพี้ยน แต่ไฟล์ข้างในอยู่ครบ (ดู `docs/TODO_สิ่งที่ขาด_TH.md`)
- ทดสอบสุดท้ายบน VPS จริงเกณฑ์เดียวกับ TODO: login ได้ → เห็นเซิร์ฟเวอร์ “คริส” → สร้างตัวละคร → เข้าเมือง Juno ได้ และเปิด 4 ห้องพร้อมกัน

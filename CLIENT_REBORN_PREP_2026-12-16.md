# Client Prep — LastChaos Reborn + LC2015 Pro (2026-12-16)

ลำดับงานตามที่สั่ง: **เตรียม client ให้พร้อมก่อน แล้วค่อย compile เซิร์ฟเวอร์**
เซิร์ฟเวอร์หลักที่เราจะทำคือฝั่ง Reborn (อ้างอิง https://lastchaosreborn.com/) ประกอบกับไฟล์
**LC2015 Pro** ใน Google Drive — งานรอบนี้อัปขึ้น GitHub เฉพาะส่วนเตรียม client + ซอร์สเซิร์ฟเวอร์
ส่วนการ compile (`make usa`) และ boot จะทำในเฟสถัดไปหลังอ่านรายงานตรวจ client

## 1. Client เป้าหมาย (ไม่ได้ commit ตัวไบนารีขึ้น Git)

| รายการ | ค่า |
|---|---|
| ไฟล์ | `Lastchaos-Reborn-Client-Patch10.5.zip` |
| ที่เก็บ | Google Drive, file id `1bMrJc6m4GwZs4pzea-6PtU86SmVtxM5Y` |
| ขนาด | 3,698,199,335 bytes (~3.7 GB) |
| แก้ไขล่าสุดใน Drive | 2026-12-07T17:38:18Z |
| เว็บอ้างอิง | https://lastchaosreborn.com/ (เช็ค 2026-12-16: เป็นเว็บ community ของเซิร์ฟเวอร์; โพสต์ GM ในแชทล่าสุดแจ้งว่า “เปิดให้โหลดแพตช์แล้ว”) |

ค้นพบไฟล์นี้จาก `.github/workflows/inspect-reborn-client.yml` ใน `LC2015_Pro.zip` ซึ่งอ้าง
Drive file id เดียวกันนี้ (การค้นชื่อไฟล์ `Reborn` ใน Drive รอบก่อนพลาดไฟล์นี้ —
ขอแก้ข้อมูลตรงนี้: ไฟล์มีอยู่จริงใน Drive ครับ)

**เหตุผลที่ไม่ commit ตัว zip ขึ้น GitHub:** ไฟล์ 3.7 GB เกินลิมิต 100 MB/ไฟล์ของ GitHub
และ repo เป็น public — ตัว client จึงคงไว้ใน Drive เหมือนเดิม ส่วน CI จะดึงจาก Drive
ด้วย file id ข้างบน ([ดูรายการกันพลาดใน .gitignore](.gitignore) ท้ายไฟล์:
`Lastchaos-Reborn-Client-*.zip`, `/client_reborn/`)

## 2. สิ่งที่นำเข้า GitHub รอบนี้ (branch `arena/955c34ae-lc2015`)

ดึงจาก `LC2015_Pro.zip` (1,069 ไฟล์, 45.0 MB uncompressed) เฉพาะส่วนที่เกี่ยวข้องแบบไม่ทับของเดิม:

- `.github/workflows/inspect-reborn-client.yml` — workflow ตรวจ client (รันบน push ของไฟล์นี้/สคริปต์)
- `.github/scripts/inspect_client.py` — รอบ 1: โครงสร้าง zip, IP lock, version, เทียบ
  `strClient_th.lod` ของเรา (`famoh/mirrors/strClient_th.lod.mirror`)
- `.github/scripts/fingerprint_client.py` — รอบ 2: fingerprint โปรโตคอล/เวอร์ชัน/พอร์ต
  เทียบกับซอร์สเซิร์ฟเวอร์ `famoh/source/server-june2015`
- `.github/scripts/locate_addr.py` — รอบ 3: หาว่า client เก็บที่อยู่เซิร์ฟเวอร์ไว้ตรงไหน
  (`lccnct`/`stobm`/launcher config) และ launch args
- `famoh/source/server-june2015/` — **ซอร์สเซิร์ฟเวอร์ฝั่ง Linux 865 ไฟล์** (`.cpp` 280, `.h` 403,
  `.c` 50, Makefile แยกโมดูล + `Server.sln`) เป็นต้นเดียวกับใน `LC2015_Pro_PC.zip`
  ยัง**ไม่ได้ compile** รอบนี้ (ไม่มี executable ของ LoginServer/GameServer ฯลฯ ใน zip —
  มีแค่ไลบรารีสำเร็จรูปเดิมใน `LIB/`)

รายงานจาก CI จะถูก commit กลับเข้า branch อัตโนมัติที่ `reports/client-*-<run-id>.md`

## 3. สิ่งที่ยังไม่ได้นำเข้า / ไม่ทับของเดิมในรอบนี้

- Workflow ฝั่ง compile/boot (`build-server-june2015.yml`, `boot-server.yml`, `boot-full.yml`)
  และสคริปต์ `gen_configs.py`, `extract_schema.py`, `schema_boot.sql(.gz)` — รอเฟสถัดไป
  หลังอ่านรายงานตรวจ client ตามลำดับ “client พร้อมก่อนค่อย compile”
- `famoh/translations/work/*` (WIP ของรอบแปล batch2/squest/sskill) และ `image-search/*`
  (รูปไอคอน/สกรีนช็อต) — คงไว้ใน Drive zip ก่อน ไม่งั้นปนกับงาน client รอบนี้
- ไฟล์ที่ทับกับ repo เดิมและ**ต่างกัน ให้คงเวอร์ชัน repo เดิมไว้** (ตรวจแล้วฝั่ง zip เพี้ยนกว่า):
  - `famoh/client/.../UISelectServer.cpp`: repo ใช้ `\xca\xc7\xd2` (`cac7d2…` = “ห้อง” TIS-620
    ผ่าน harness `famoh/harness/`) ส่วน zip ใช้ `\xcb\xe9\xcd\xa7` คนละชุดไบต์ (น่าสงสัยว่าเพี้ยนจาก encoding)
  - `strClient_th.lod` (ทั้ง `String/`, `StringUSA/`, mirror): repo `eb35aba3…` 286,573 B
    ตรงกับรายงาน batch1 2026-12-14 ส่วน zip เป็น `e769cc43…` 229,620 B คนละสายงาน
  - `RUNBOOK_target_host.md`, `UISelectServer.channel-thai.patch`, `Readme.Strings.lod.txt`,
    `grep_game.txt` ต่างเล็กน้อย — เก็บของ repo ไว้ก่อน รีวิวแยกทีหลัง

## 4. คำถามที่รายงานรอบ inspect ต้องตอบให้ได้

1. `Bin/Nksp.exe` ของ Reborn เป็นเวอร์ชัน/โปรโตคอลอะไร เทียบกับเซิร์ฟเวอร์มิถุนายน 2015
   (login version `20141219`, build `15000.6`) ใช้ด้วยกันได้เลยไหม หรือต้องแพตช์ฝั่งใดฝั่งหนึ่ง
2. client ชี้ไปเซิร์ฟเวอร์ไหน/พอร์ตอะไร (คาดหวัง login `4001`, ช่อง `4101/4113/4114`)
   และจุดที่ต้องแก้เพื่อให้ชี้มาเซิร์ฟเวอร์ของเรา (`lccnct.dta`/config/launcher)
3. `strClient_th.lod` ฝั่งไทยของเรา (7,207 records) ใส่กับ client ตัวนี้ได้ไหม (จำนวน id/โครงสร้าง)
4. มี locale `th` และไฟล์ที่ต้องใช้ต่อ (Bin/DLL/Data) ครบไหมสำหรับเปิดเกมจริง

## 5. ขั้นต่อไป (หลังเห็นรายงาน)

1. อ่าน `reports/client-*.md` จาก CI run แรก
2. นำเข้า workflow ฝั่ง build/boot จาก LC2015 Pro แล้วค่อย compile เซิร์ฟเวอร์ (`make -j usa`)
3. แพตช์ที่อยู่เซิร์ฟเวอร์ใน client ตามผลรอบ locate-addr แล้วทดสอบ login ด้วย client จริง
   (`Nksp.exe +connect <IP เซิร์ฟเวอร์ของเรา>`)

## 6. ผลรัน CI จริง 2026-12-16 — ติดโควต้า Google Drive (ไม่ใช่โค้ด)

| Run | สิ่งที่เกิด | ผล |
|---|---|---|
| 49784122721 | ใช้ curl confirm-flow แบบเดิม | ได้ HTML กลับมา (`magic=3c21` = `<!`) |
| 49784299393 | เปลี่ยนเป็น `gdown --id …` | ไฟล์ว่าง (สาเหตุจริงอยู่แถวถัดไป) |
| 49784556110 | เพิ่มขั้นบันทึก diagnosis | ตัวขั้นบันทึกพังเอง (pipefail ตอนไฟล์ไม่มี) → แก้ให้ทนข้อผิดพลาด |
| 49784717563 | diagnosis สำเร็จ (`reports/download-diagnosis-49784717563.md`) | `gdown: error: unrecognized arguments: --id` (gdown รุ่นใหม่ตัดแฟล็กนี้) |
| 49784897247 | แก้เป็น `gdown "<drive file URL>"` | **Google Drive ตอบ: “Too many users have viewed or downloaded this file recently… may take up to 24 hours”** (`reports/download-diagnosis-49784897247.md`) |

ข้อเท็จจริงประกอบ: ไฟล์เป็นของบัญชีอื่นและแชร์มาบัญชีที่เชื่อมอยู่กับระบบเมื่อ
2026-12-16 (สถานะฝั่งผู้รับ: `can_download=true`, `can_copy=true`, `can_share=false`)
โควต้าดาวน์โหลดแบบสาธารณะของ Drive จึงอยู่ในระดับไฟล์ต้นฉบับ ไม่ได้แก้ด้วยโค้ดฝั่งเรา

ทางเลือกปลดล็อก (เลือกอย่างใดอย่างหนึ่ง):

1. **รอโควต้ารีเซ็ต** (Google ระบุสูงสุด ~24 ชม.) แล้วรัน workflow ซ้ำ
   (หลัง merge เข้า `main` ใช้ปุ่ม Run ของ `workflow_dispatch` ได้)
2. **เจ้าของไฟล์ทำสำเนาใหม่** เป็น file id ใหม่ (โควต้านับใหม่) แล้วแชร์แบบ
   anyone-with-the-link — จากนั้นแก้ file id ใน workflow จุดเดียว
3. **ทำสำเนาเข้า Drive บัญชีเราเอง** (ต้องมีพื้นที่ว่าง ≥ 3.7 GB) แล้วตั้งแชร์
   anyone-with-the-link บนไฟล์สำเนา (ต้องอนุมัติการแชร์สาธารณะก่อนทำให้)
4. **หา direct download URL นอก Drive** จากเว็บ Reborn ถ้ามี แล้วให้ขั้น download
   ใช้ URL นั้นแทน

สถานะปัจจุบัน: pipeline เตรียม client + ซอร์สเซิร์ฟเวอร์อยู่บน GitHub branch นี้ครบ
แต่ “ตรวจ client จริง” ยังไม่ผ่านเพราะโควต้า Drive — ยังถือว่า **client ยังไม่พร้อม**
จนกว่า `reports/client-*.md` ชุดจริงจะออก

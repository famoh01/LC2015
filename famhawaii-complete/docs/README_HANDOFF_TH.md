# Fam Hawaii (LastChaos TH) – เอกสารส่งต่อสำหรับเปิดเซิร์ฟจริง

> สำหรับ AI/คนที่รับงานต่อ: อ่านไฟล์นี้ไฟล์เดียวก็รู้ทั้งหมดว่าเซิร์ฟอยู่ไหน ติดตั้งยังไง และมีจุดไหนต้องระวัง
> เจ้าของงานไม่มีพื้นฐานเทคนิค ให้ AI ทำแทนทั้งหมด ตอบสั้น ชัด บอกชื่อไฟล์ชัดเจน

## 1. ภาพรวม
- เกม: LastChaos ฝั่งเซิร์ฟเวอร์ november-2018 (openlastchaos), เลเวลตัน **185**, 7 อาชีพ (รวม Night Shadow)
- ตัวเกมฝั่งผู้เล่น: ภาษาไทย ใช้ exe TH ที่มีอยู่แล้ว (**ห้าม rebuild exe**)
- ชื่อเซิร์ฟในหน้าเลือกเซิร์ฟ: **"คริส"** มี 4 ห้อง (ch1–ch4) และมีคำสั่งดูคนออนไลน์รายห้อง
- เป้าหมาย: ให้เช่า 100–200 ID, ออนไลน์พร้อมกันราว 50 คน
- เครื่องที่แนะนำ: VPS 4 core / 8 GB RAM / 80 GB SSD, **Ubuntu 24.04**

## 2. ไฟล์ทั้งหมด (Google Drive โฟลเดอร์ **LC2018** `1OBB1qCtI_EewCrHOXYwtCkS-CVtyL7Fb`)
| ลำดับ | ไฟล์ | Drive ID | ใช้ทำอะไร |
|---|---|---|---|
| 1 | `1_FamHawaii_Complete_TH2018.zip` (2.2 GB) | `1LBeuq8ZDy_rZ8ciVnHapAao6gvS_ClNS` | **เซิร์ฟ** ใช้โฟลเดอร์ `server_ready/` |
| 2 | `2_FamHawaii_Update_CashShop_IP.zip` | `1x-k_p9ehI6biO3hn1OsqBA1_0FO5fY8Q` | ร้าน Cash ไทย + billing + fix_expiry |
| 3 | `3_FamHawaii_Update_Kris_4CH_v2.zip` | `1ITPbs0aGViCZNYRgfzH5MrudS6VA0szh` | 4 ห้อง + ชื่อ "คริส" + online.sh |
| 4 | `4_FamHawaii_Complete_TH2018_PLAYABLE.zip` (2.2 GB) | `18wRzY4MEXnyFugkhGt7k5A2rWE4TTfZT` | **ตัวเกมผู้เล่น** `client_game/` (Bin ที่เล่นได้) |
| 4b | `4b_FamHawaii_Launcher_v2.zip` (53 MB) | `10oFLMEdBk9NjQSxzbZRVkLr9cxgMNMqU` | LC.exe + เซิร์ฟแพตช์ (ต้องใช้คู่ไฟล์ 5) |
| 5 | `5_FamHawaii_Update_Launcher_TH.zip` | `14JfQRLd71IwynD3pgYm6S9MpAFQDvJsS` | Launcher ไทย (auto-patch + ปุ่มเริ่ม) |
| 6 | `6_FamHawaii_TH2018_ClientFix.zip` | `1iFGaEPIFtpgMM-yT8mZFc8FFbO0O_mCI` | แก้แครชตัวเกม (ใช้เมื่อจำเป็น) |
| 7 | `7_FamHawaii_Handoff.zip` | (ดูในโฟลเดอร์) | แพ็กนี้: ไฟล์แก้ล่าสุด + SQL + เอกสาร |

ดาวน์โหลดไฟล์ public ด้วย:
`curl -L -o X.zip "https://drive.usercontent.google.com/download?id=<ID>&export=download&confirm=t"`

zip อัปเดตทุกตัว: โฟลเดอร์ `1_*` = ใส่ทับใน `server_ready/`, โฟลเดอร์ `2_*` = ใส่ทับในโฟลเดอร์เกม

**ไฟล์ใหญ่ห้ามใส่ใน git** (GitHub จำกัดไฟล์ละ 100 MB) ให้เก็บบน Drive แล้วให้สคริปต์/CI ดาวน์โหลดเอา

## 3. ลำดับติดตั้งเซิร์ฟ (Ubuntu 24.04)
> **ทางลัด:** `sudo bash install.sh --ip <IP> --channels 4` (ไฟล์ `0_install.sh` ใน Drive / `deploy/install.sh` ใน GitHub)
> สคริปต์นี้ทำทุกขั้นด้านล่างให้ + firewall + systemd + backup
> ไฟล์เพิ่ม: `4b_FamHawaii_Launcher_v2.zip` `10oFLMEdBk9NjQSxzbZRVkLr9cxgMNMqU` (LC.exe + เซิร์ฟแพตช์)

1. `apt install mariadb-server libboost-all-dev liblog4cxx-dev libjsoncpp-dev unzip python3`
   - GameServer ต้องการ `libjsoncpp.so.26` ถ้ามีแค่ .so.25 ให้ symlink:
     `ln -s /usr/lib/x86_64-linux-gnu/libjsoncpp.so.25 /usr/lib/x86_64-linux-gnu/libjsoncpp.so.26`
2. แตกไฟล์ 1 (Complete) → ใช้ `server_ready/` เป็นโฟลเดอร์เซิร์ฟ (เรียกว่า R)
3. ทับด้วย `1_*` ของไฟล์ 2 (CashShop_IP) แล้วตามด้วย `1_*` ของไฟล์ 3 (Kris v2)
4. ทับด้วยไฟล์ในแพ็กนี้: `server_update/scripts/fix_expiry.sh` (v2)
5. ติดตั้ง `config/60-famhawaii.cnf` เข้า mariadb แล้ว `systemctl restart mariadb`
6. `bash R/scripts/setup_database.sh --yes`
7. ตั้ง IP: `bash R/scripts/set_ip.sh <PUBLIC_IP>` (หรือแก้ `FH_PUBLIC_IP` ใน `R/config/famhawaii.env`)
   - จำนวนห้อง: `FH_CHANNELS=4` (1–8)
   - อยู่หลัง NAT: เซิร์ฟ bind 0.0.0.0 แล้วส่ง IP ภายนอกผ่าน EX_IP_k (configure.py ทำให้แล้ว)
8. รัน SQL ในแพ็กนี้: `sql/01_title95_gm_light.sql` (DB `famhawaii_data`)
9. สร้างไอดี: `bash R/scripts/create_account.sh <id 3-20 ตัว> <pass>`
10. เปิด: `bash R/scripts/famhawaii.sh start` / `stop` / `status` / `online [watch]`

### Port / Firewall
- เปิดออกภายนอก (TCP): **4001** (login), **4101 4111 4121 4131** (ch1–4), **8080** (patch ของ launcher)
- ภายในเครื่องเท่านั้น: 4006 connector, 4112 messenger, 3000 helper, 50401 subhelper, 8888 billing, 3306 mariadb

### DB
- `famhawaii_data` = ข้อมูลเกม (t_item, t_title, t_option, catalog)
- `famhawaii_db` = ตัวละคร (t_characters, t_wear_inven, t_inven0X, t_titlelist, t_guild...)
- `famhawaii_auth` = ไอดี (bg_user)
- เข้า root: `sudo mariadb`
- Log: `R/LogFiles/server.log` (ดูคำว่า `LOGIN OK`, `JOIN`, `CLOTHES EXPIRE`, `GM COMMAND`)

## 4. ตัวเกมฝั่งผู้เล่น (สำคัญ)
ให้ใช้ **Bin ของ PLAYABLE** + `Data/etc/ps.dat` / `ps.ini` แบบ country 3
แล้ว **ต้องใส่ไฟล์ในแพ็กนี้** `client_update/Data/` ทับลงใน `Data/` ของเกม:
| ไฟล์ | ทำไมต้องใส่ |
|---|---|
| `itemAll.lod`, `itemALL_th.lod`, `setItemALL_th.lod` | ถ้าไม่ใส่ Bin ของ PLAYABLE อ่านไอเทมไม่ได้ → **ตัวละครล่องหน เห็นแค่หัว** (log ตัวเกมขึ้น `this item not parsing! itemindex: 0`) |
| `titletool.lod` | ฉายา 95 (GameMaster) มี **แสง GM สีเหลืองทอง** (`Item_support_YEL`) + MP +7 |

ห้ามใส่: `Data/Etc/` ของ PLAYABLE ซ้อนกับ `Data/etc/` (ตัวพิมพ์ต่างกัน → ตัวเกมแครช), `armor_preview.bin` ของ PLAYABLE
อย่าเปลี่ยน `catalog.lod` (ร้านไทย) และ `strClient_th.lod` (ชื่อ "คริส") ของเรา

- IP ฝั่งเกม: `sl.dta` (มีตัวแก้คลิกเดียว `FamHawaii_SetIP.bat`) เปิดเกม: `Bin\Nksp.exe fkzktlfgod!` หรือผ่าน Launcher
- ต้องติดตั้ง VC_redist x86 บนเครื่องผู้เล่น

## 5. ตัวละคร GM (ทดสอบในเกมแล้ว)
- Knight ชื่อ **GM** เลเวล 185, HP 9,999,999 / MP 999,999, ฉายา GameMaster + แสงทอง
- ชุดคาวบอย (ไนท์) +15 + ดาบคู่ "ดับเบิ้ลก้างปลา" +15, ไม่มีกิลด์, สิทธิ์ GM (a_admin=10)
- วิธีทำ: ในเกมสร้าง Knight ด้วยชื่อชั่วคราว (ตัวเกม **ไม่ให้ตั้งชื่อ "GM"**: ต้องยาว 4–16 ตัว และ GM เป็นคำต้องห้าม) → ออกเกม → แก้ `@tmp` ใน `sql/02_make_gm_knight.sql` → รันตอนตัวละคร **ออฟไลน์**
- คำสั่ง GM ในเกม: พิมพ์ `/whoami` ก่อน (ครั้งแรก `/goto` มักไม่ติด) แล้ว `/go_zone 0 0` = กลางเมืองจูโน่
- รูปตัวอย่าง: `screenshots/`

## 6. ปัญหาที่เจอแล้วและวิธีแก้ (อ่านก่อนแก้อะไร)
1. **ของมีเวลา (ชุดแต่ง/ฉายา) ใส่ผ่าน DB แล้วหายตอนล็อกอิน**: ถ้า `a_used<=0` เซิร์ฟถือว่าหมดอายุ (log `CLOTHES EXPIRE`) ให้ตั้ง `a_used=2000000000` / ฉายาตั้ง `a_endtime=2000000000`
   - `fix_expiry.sh` v2 ในแพ็กนี้เพิ่ม flag `1<<28` (ชุดคาวบอย, ดาบก้างปลา ฯลฯ) ซึ่งตัวเดิมไม่รู้จัก
2. ตัวละครใหม่ได้ฉายาเริ่มต้น (index 23) ทับฉายาที่ตั้งไว้ตอนเข้าเกมครั้งแรก → ให้ลบแถวอื่นใน `t_titlelist` แล้วตั้ง `a_title_index` ใหม่หลังเข้าเกมครั้งแรก
3. ค้างหน้าเลือก/สร้างตัวละครเกิน ~60–70 วินาที เซิร์ฟตัดการเชื่อมต่อ (`bnf read time out`) เป็นปกติของเซิร์ฟ
4. Knight: สูตร MP ได้เลขคู่เสมอ ถ้าต้องการเลขคี่ให้ใช้ option ของฉายา (t_option type 5 = MP, level 1 = +7)
5. กิลด์ใส่ผ่าน DB ต้องรีสตาร์ตเซิร์ฟถึงจะโหลด (Helper โหลดตอนเปิด)
6. ห้ามแก้ไฟล์ GameServer ขณะรันอยู่ / แก้ DB ตัวละครเฉพาะตอนตัวนั้นออฟไลน์
7. ร้าน Cash ขึ้น `[2416]` = billing (port 8888) ไม่ได้รัน
8. Night Shadow: ชุด `_018` ทำให้ล่องหน (ใช้ 6161–6165), ผม/หน้า ต้องเป็น 1/1
9. ชื่อสินค้าในร้านยาวเกิน ~28 ตัวอักษรจะล้นกรอบ
10. `.sht/.sat` เป็น big-endian u16, `itemAll.lod` = i32 count + record คงที่ (PLAYABLE = 449 byte), `titletool.lod` = i32 count + record 234 byte (effect name @5, option int[5] @205, level byte[5] @225)

## 7. งานที่ยังค้าง (ยังไม่ได้ทำ)
- FH_START_CASH (เงิน cash เริ่มต้น) ยังไม่ได้ทำ
- jsoncpp symlink ยังไม่อยู่ในสคริปต์ install_deps
- SetIP.bat และ Launcher ไทยยังไม่ได้ทดสอบบน Windows จริง
- รหัสผ่านใน DB เป็น plaintext, ยังไม่มีระบบ backup, ยังไม่ได้ทดสอบโหลด 50 คน
- ชื่อสินค้าร้านยังเป็นอังกฤษ ~90 รายการ
- 4 ห้องยังไม่ได้ทดสอบกับผู้เล่นจริงพร้อมกัน
- **ไอดีทดสอบ `test` / 1234 ให้ลบหรือเปลี่ยนรหัสก่อนเปิดจริง**
- ยังไม่ได้ตอบ: ให้เช่าแบบฟรีหรือเก็บเงิน

## 8. ไฟล์ในแพ็กนี้
```
README_HANDOFF_TH.md            เอกสารนี้
client_update/Data/             4 ไฟล์ ใส่ทับ Data/ ของเกม (ผู้เล่นทุกคนต้องได้)
server_update/scripts/fix_expiry.sh   v2 ใส่ทับ R/scripts/
sql/01_title95_gm_light.sql     แสง GM ฝั่งเซิร์ฟ (famhawaii_data)
sql/02_make_gm_knight.sql       สร้างตัว GM (famhawaii_db)
server_notes/rzip_drive_zip.py  ดึงไฟล์เดี่ยวจาก zip บน Drive โดยไม่ต้องโหลดทั้งก้อน
screenshots/                    รูป GM ในเกม
```

# กู้คืนกล่องทดสอบจาก `Arena Ai2018.zip` (แบ่งชิ้นอัป Drive)

> อัปเดต: 2026-12-15 — ใช้เมื่อ sandbox ถูกรีเซ็ต และตัวเชื่อม Drive โหลดไฟล์ใหญ่เกิน 100 MB ไม่ได้

## ไฟล์ต้นฉบับ (Drive My Drive — "Arena Ai2018.zip")
- Drive ID: `1MzQ6wC9UT44T4BcNpTEII7g2cC_ibIiT`
- ขนาด: **554,364,253 bytes**
- MD5: `f5e9fce8ad76fb99c6aa7a486ae3fed4`
- SHA-256: `5759c62d79d848e8d1c3653fc6efa5b3d94f937f9b8473f093e9b95ddacac8f0`

## วิธีแบ่งฝั่งผู้ใช้ (7-Zip บน Windows)
1. คลิกขวา `Arena Ai2018.zip` → **7-Zip → Add to archive...**
2. ตั้งค่า: Archive `Arena_src.zip` / Archive format `zip` / Compression level `Store`
   / **Split to volumes, bytes = `90M`** → OK
3. ได้ 6 ไฟล์: `Arena_src.zip.001` … `Arena_src.zip.006`
   (ชิ้น 1–5 = 94,371,840 bytes, ชิ้น 6 ≈ 82.5 MB)
4. อัปโหลดทั้ง 6 ไฟล์ขึ้น Drive โฟลเดอร์ใหม่ **Arena Ai2018 parts** (ไม่ต้องเปลี่ยนการแชร์)

ทางเลือก cmd: `"C:\Program Files\7-Zip\7z.exe" a -tzip -mx0 -v90m Arena_src.zip "Arena Ai2018.zip"`

## วิธีประกอบฝั่ง sandbox (หลังผู้ใช้อัปครบ)
1. เรียกตัวเชื่อม Drive `download_file` ทีละไฟล์ (≤ 100 MB ต่อไฟล์) แล้วย้ายเข้า `/tmp/dl/`
2. รวมชิ้น: `cat Arena_src.zip.00* > /tmp/dl/Arena_src.zip`
3. แตก zip ชั้นนอกด้วย Python `zipfile` → ได้ `Arena Ai2018.zip`
4. ตรวจ MD5/SHA-256 ให้ตรงกับด้านบน
5. แตก `Arena Ai2018.zip` ลง `/tmp` หรือ `/home/user/LC-/.arena/` (นอก git)
   — ภายในคาดว่ามีไฟล์สภาพแวดล้อม/สคริปต์ restore ของรอบก่อน

## ข้อจำกัดที่ต้องรู้ก่อน
- รอบ 2026-12-15 นี้ที่ sandbox เปิดเฉพาะ github.com / pypi / npm → `apt-get` ติดต่อ debian ไม่ได้
  จึงยังลง wine / MariaDB / Xvfb ไม่ได้ ถ้า zip ไม่ได้พกของเหล่านี้มา ต้องทำบนเครื่องผู้ใช้เองหรือรอเน็ตเปิด

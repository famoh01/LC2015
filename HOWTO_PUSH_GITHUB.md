# คู่มือ push งานขึ้น GitHub (สำหรับแชทใหม่ / เครื่องอื่น)

## เนื้อหาไฟล์นี้
- งาน LC2015 EP4 Thai localization ทั้งหมด = **repo git พร้อม history** (commit `f92e84c` + commit gitignore)
- โครงสร้าง: `famoh/` (translations, step1, patches, harness, mirrors, client/src), `audit/LC2015/Client/` (.lod ที่แปลแล้ว 6 ชุด + StringUSA mirrors + Readme), `LC_FAMOH_Directive_2026-12-14_Report*.md` (รายงานฉบับเต็ม), `.gitignore`
- 99 ไฟล์ / ~13.5 MB — **ไม่มี** binaries/DB dump/swapfile/tarball (ตาม .gitignore)

## เป้าหมาย
- Repo: **https://github.com/famoh01/LC2015** (branch `main`, ว่างเปล่า รอรับ)
- เจ้าของ token/บัญชี: famoh01

## ขั้นตอน
1. แตก zip ลงโฟลเดอร์ว่าง
2. ตรวจ remote: `git remote -v` ต้องชี้ `https://github.com/famoh01/LC2015.git` (ตั้งไว้แล้วใน .git/config — ถ้าไม่มี: `git remote add origin https://github.com/famoh01/LC2015.git`)
3. Push: `git push -u origin main`
4. ต้องมีสิทธิ์เขียน: ใช้ GitHub connector ของ Arena (ถ้ามี) หรือ PAT ที่มีสิทธิ์ **Contents: Read and write** (fine-grained token ของบัญชี famoh01)

## ข้อควรระวัง
- ห้าม commit ไฟล์คีย์/token (`.gitignore` กัน `google_drive/`, `.git-credentials` ไว้แล้ว — อย่า force-add)
- repo นี้เป็น **public** — เจ้าของยืนยันเลือกแล้ว; ไฟล์รันบุ๊กมีข้อมูลเซิร์ฟเวอร์ (พาสเวิร์ด DB test) ควรเปลี่ยนภายหลัง
- เนื้อหาการแปล = ลำดับ visual order (อ้างอิง ground truth จาก t_npc dump) — อย่า normalize เป็น logical order
- รายละเอียดงาน/สถิติ/remainder ทั้งหมด: อ่าน `LC_FAMOH_Directive_2026-12-14_Report_2.md`

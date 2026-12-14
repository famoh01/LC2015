import struct, json, re, sys, os, hashlib
sys.path.insert(0, '/home/user/famoh/translations')
import thai_engine as T

PRISTINE = '/home/user/famoh/mirrors/strClient_th.lod.bak2'
SRC = '/home/user/audit/LC2015/Client/Local/th/String/strClient_th.lod'
data = open(PRISTINE, 'rb').read()
hdr = data[:8]
recs = []
o = 8
while o < len(data):
    rid, = struct.unpack('<I', data[o:o+4]); o += 4
    l, = struct.unpack('<I', data[o:o+4]); o += 4
    recs.append([rid, data[o:o+l]]); o += l
assert o == len(data) and len(recs) == 7207

UI = {
 'OK': 'ตกลง', 'Cancel': 'ยกเลิก', 'Yes': 'ใช่', 'No': 'ไม่ใช่',
 'Attack': 'โจมตี', 'Move': 'เดิน', 'Run': 'วิ่ง', 'Walk': 'เดิน',
 'Jump': 'กระโดด', 'Sit': 'นั่ง', 'Stand': 'ยืน', 'Stop': 'หยุด',
 'Close': 'ปิด', 'Open': 'เปิด', 'Save': 'บันทึก', 'Load': 'โหลด',
 'Delete': 'ลบ', 'Create': 'สร้าง', 'Edit': 'แก้ไข', 'Apply': 'ยืนยัน',
 'Confirm': 'ยืนยัน', 'Accept': 'ยอมรับ', 'Reject': 'ปฏิเสธ',
 'Buy': 'ซื้อ', 'Sell': 'ขาย', 'Trade': 'แลกเปลี่ยน',
 'Inventory': 'ช่องเก็บของ', 'Equipment': 'อุปกรณ์',
 'Skill': 'ทักษะ', 'Quest': 'เควส', 'Map': 'แผนที่', 'Menu': 'เมนู',
 'Status': 'สถานะ', 'Option': 'ตัวเลือก', 'Help': 'ช่วยเหลือ',
 'Search': 'ค้นหา', 'Reset': 'รีเซต', 'Start': 'เริ่ม', 'End': 'จบ',
 'Exit': 'ออก', 'Back': 'กลับ', 'Next': 'ถัดไป', 'Prev': 'ก่อนหน้า',
 'Home': 'หน้าหลัก', 'Name': 'ชื่อ', 'Level': 'เลเวล',
 'HP': 'HP', 'MP': 'MP', 'EXP': 'EXP', 'Guild': 'กิลด์', 'Party': 'ปาร์ตี้',
 'Friend': 'เพื่อน', 'Whisper': 'กระซิบ', 'Shout': 'ตะโกน',
 'Gold': 'ทอง', 'Weight': 'น้ำหนัก', 'Shop': 'ร้านค้า',
 'Player': 'ผู้เล่น', 'Monster': 'มอนสเตอร์',
 'Server': 'เครื่องแม่ข่าย', 'Channel': 'ห้อง', 'Game': 'เกม',
 'Attack Power': 'พลังโจมตี', 'Defense': 'ป้องกัน',
 'Magic': 'เวทมนตร์', 'Item': 'ไอเทม', 'Weapon': 'อาวุธ',
 'Armor': 'เกราะ', 'Shield': 'โล่', 'Potion': 'ยา', 'Quest Log': 'บันทึกเควส',
 'Sound': 'เสียง', 'Music': 'ดนตรี', 'Graphics': 'กราฟิก',
 'Window': 'หน้าต่าง', 'Full Screen': 'เต็มหน้าจอ',
 'Mouse': 'เมาส์', 'Keyboard': 'คีย์บอร์ด',
}

AUX = {'is','are','was','were','has','have','had','can','cannot','could','will','would','shall','should','must','do','does','did','please','been','being','am',"'re","'ve","'ll","'d","n't",'not'}
def classify(b):
    t = b.rstrip(b'\0').decode('tis-620', 'replace')
    if not t.strip(): return 'empty', t
    if any(c >= 0x80 for c in b): return 'thai', t
    if not re.search(r'[A-Za-z]', t): return 'other', t
    words = re.findall(r"[A-Za-z']+", t)
    aux = any(w.lower() in AUX for w in words)
    if '?' in t: return 'sentence', t
    if len(words) <= 4 and not aux: return 'label', t
    if len(words) <= 2: return 'label', t
    return 'sentence', t

def ph(s):
    return (len(re.findall(r'%s', s)), len(re.findall(r'%d', s)), len(re.findall(r'%I64d', s)), s.count('%%'), s.count('\r\n'))

def toks_ok(t, nt):
    if t.count('[') != nt.count('[') or t.count(']') != nt.count(']'):
        return False
    toks = re.findall(r'\d+', t)
    pos = -1
    for tok in toks:
        j = nt.find(tok, pos + 1)
        if j < 0: return False
        pos = j
    return True

used = {}
real = T.translit
def spy(w):
    used.setdefault(w, 0); used[w] += 1
    return real(w)
T.translit = spy

labels, sentences = [], []
for rid, b in recs:
    kind, t = classify(b)
    if kind == 'label': labels.append((rid, t))
    elif kind == 'sentence': sentences.append((rid, t))

trans, quarantined = {}, []
for rid, t in labels:
    if t in UI:
        thai = UI[t]
    else:
        used.clear()
        thai = T.translate_name(t)
        if used:
            quarantined.append({'id': rid, 'text': t, 'why': 'translit'}); continue
    if ph(t) != ph(thai) or not toks_ok(t, thai):
        quarantined.append({'id': rid, 'text': t, 'why': 'audit'}); continue
    trans[rid] = thai.encode('tis-620')

# --- template batch: hand translations (composer = visual order = ground truth convention) ---
TMPL = {
'Dexterity : Increased hit rate and evasion.': 'ความคล่องแคล่ว : เพิ่มอัตราโจมตีและการหลบหลีก',
'Intelligence : Increase in magic defence\r\nand chances for first strike.': 'สติปัญญา : เพิ่มการป้องกันเวทมนตร์\r\nและโอกาสโจมตีก่อน',
'Constitution : Increase in HP, MP and \r\npotion efficiency.\r\n': 'พลังชีวิต : เพิ่ม HP, MP และ\r\nประสิทธิภาพของยา\r\n',
'Constitution : Increase in HP, MP and \r\npotion efficiency.': 'พลังชีวิต : เพิ่ม HP, MP และ\r\nประสิทธิภาพของยา',
'You do not have enough gold.': 'เจ้ามีทองไม่เพียงพอ',
'The character is occupied with\r\nsomething else.': 'ตัวละครกำลังติดอยู่กับ\r\nอย่างอื่น',
'Strength : Increased damage, defence and\r\nencumbrance limit.': 'พละกำลัง : เพิ่มดาเมจ การป้องกัน และ\r\nขีดจำกัดน้ำหนัก',
'Player is off-line.': 'ผู้เล่นออฟไลน์',
'Invalid Account ID or Password.': 'ไอดีหรือรหัสผ่านไม่ถูกต้อง',
'Please select a character.': 'กรุณาเลือกตัวละคร',
'Character name not found.': 'ไม่พบชื่อตัวละคร',
'Required level : Level {D} and above\r\nRequired skill : Mana Break level {N}': 'เลเวลที่ต้องการ : เลเวล {D} ขึ้นไป\r\nทักษะที่ต้องการ : มานาเบรก เลเวล {N}',
'Strength : Increased damage,defence and\r\nencumbrance limit.': 'พละกำลัง : เพิ่มดาเมจ การป้องกัน และ\r\nขีดจำกัดน้ำหนัก',
'Conditions do not match.': 'เงื่อนไขไม่ตรงกัน',
'Duration: August {N} ~ {N} am regular\r\nmaintenance': 'ระยะเวลา: สิงหาคม {N} ~ {N} น. บำรุงรักษา\r\nตามปกติ',
'How can I help you?': 'ข้าช่วยอะไรเจ้าได้บ้าง?',
'Your inventory is full.': 'ช่องเก็บของของเจ้าเต็ม',
'Receive [Go to {N} Rounds] Prayer Box - Cheering Cards x{N}': 'รับ [ไปยังรอบที่ {N}] กล่องอธิษฐาน - การ์ดเชียร์ x{N}',
'Latin America integration associated user string': 'ข้อความผู้ใช้ที่เชื่อมโยงกับการรวมละตินอเมริกา',
'Account ID already logged on.': 'บัญชีนี้เข้าสู่ระบบอยู่แล้ว',
'These are the IP addresses for the in-game billboard': 'นี่คือที่อยู่ IP สำหรับป้ายโฆษณาในเกม',
'This is only available for level {D}~{D}\r\ncharacters.': 'ใช้ได้เฉพาะตัวละครเลเวล {D}~{D}\r\nเท่านั้น',
'You must equip the item.': 'เจ้าต้องสวมใส่ไอเทม',
'Equipped items can not be composed.': 'ไอเทมที่สวมใส่อยู่ไม่สามารถผสมได้',
'Item is in use.': 'ไอเทมกำลังถูกใช้งาน',
'You are already in Merchant mode.': 'เจ้าอยู่ในโหมดพ่อค้าอยู่แล้ว',
'Required gold : {IQ} coins': 'ทองที่ต้องการ : {IQ} เหรียญ',
'Intelligence : Increase in magic defence\r\nand chance for first strike.': 'สติปัญญา : เพิ่มการป้องกันเวทมนตร์\r\nและโอกาสโจมตีก่อน',
'Required level : Level {D} and above\r\nRequired skill : Double Stingshot level {N}': 'เลเวลที่ต้องการ : เลเวล {D} ขึ้นไป\r\nทักษะที่ต้องการ : ดับเบิลสติงช็อต เลเวล {N}',
'Required level : Level {D} and above\r\nRequired skill : Nova Break level {N}': 'เลเวลที่ต้องการ : เลเวล {D} ขึ้นไป\r\nทักษะที่ต้องการ : โนวาเบรก เลเวล {N}',
'Required Level : level {N} and above': 'เลเวลที่ต้องการ : เลเวล {N} ขึ้นไป',
'But you have to be cautious': 'แต่เจ้าต้องระวัง',
'Quest related to pet acquisition.': 'เควสที่เกี่ยวกับการได้รับสัตว์เลี้ยง',
'Target is not participating in a Guild\r\nBattle.': 'เป้าหมายไม่ได้เข้าร่วมสงคราม\r\nกิลด์',
'You cannot attack a character under level {N}': 'เจ้าไม่สามารถโจมตีตัวละครที่เลเวลต่ำกว่า {N} ได้',
"You dont have enough space to\r\nreceive.": 'เจ้ามีพื้นที่ไม่พอสำหรับ\r\nรับของ',
'Castle Siege has ended.': 'สงครามปราสาทสิ้นสุดแล้ว',
"Can't ride pet while changing from Sorcerer": 'ไม่สามารถขี่สัตว์เลี้ยงขณะเปลี่ยนจากนักเวท',
'Your level is insufficient to join the party.\r\n': 'เลเวลของเจ้าไม่พอสำหรับเข้าร่วมปาร์ตี้\r\n',
"You don't have an insect collecting box.": 'เจ้าไม่มีกล่องจับแมลง',
'You are of the wrong sex for this.': 'เพศของเจ้าไม่ถูกต้องสำหรับสิ่งนี้',
'{N} consecutive wins: {N} bonus books of melding': 'ชนะต่อเนื่อง {N} ครั้ง : คัมภีร์ผสมโบนัส {N} เล่ม',
'(Additional {N}% increase in item attack power  if you succeed)\r\n': '(พลังโจมตีของไอเทมเพิ่มขึ้น {N}% หากสำเร็จ)\r\n',
'You are already applying {S} to fellowship.': 'เจ้ากำลังใช้ {S} กับกลุ่มอยู่แล้ว',
'Distribute normal item of fellowship': 'แจกไอเทมธรรมดาของกลุ่ม',
'Player is off-line.': 'ผู้เล่นออฟไลน์',
}
def template(t):
    s = t.replace('%I64d', '{IQ}').replace('%s', '{S}').replace('%d', '{D}').replace('%%', '{P}')
    return re.sub(r'\d+', '{N}', s)
def fill(tmpl_thai, src):
    out = tmpl_thai
    nums = re.findall(r'\d+', src)
    it = iter(nums)
    out = re.sub(r'\{N\}', lambda m: next(it, '?'), out)
    out = out.replace('{IQ}', '%I64d').replace('{S}', '%s').replace('{D}', '%d').replace('{P}', '%%')
    return out

tmpl_applied, tmpl_bad, unmatched = 0, [], set(TMPL)
for rid, t in sentences:
    tpl = template(t)
    if tpl in TMPL:
        unmatched.discard(tpl)
        th = fill(TMPL[tpl], t)
        if ph(t) != ph(th) or not toks_ok(t, th):
            tmpl_bad.append((rid, t[:50])); continue
        trans[rid] = th.encode('tis-620')
        tmpl_applied += 1

out = bytearray(hdr)
for rid, b in recs:
    nb = trans.get(rid, b)
    out += struct.pack('<II', rid, len(nb)) + nb
out = bytes(out)
open(SRC, 'wb').write(out)
for dst in ['/home/user/famoh/mirrors/strClient_th.lod.mirror',
            '/home/user/audit/LC2015/Client/Local/th/StringUSA/strClient_th.lod']:
    open(dst, 'wb').write(out)
print('sha256', hashlib.sha256(out).hexdigest())
print('labels written:', len(trans) - tmpl_applied, '| template rows written:', tmpl_applied, '| template audit fails:', len(tmpl_bad))
print('labels quarantined:', len(quarantined))
print('template keys not matching any instance:', sorted(unmatched))
json.dump(quarantined, open('/home/user/famoh/translations/strClient_label_quarantine.json', 'w'), ensure_ascii=False)
rem_ids = sorted(set([r for r, _ in sentences] + [q['id'] for q in quarantined]) - set(trans))
open('/home/user/famoh/translations/strClient_remainder_ids.txt', 'w').write(','.join(map(str, rem_ids)))
print('remainder ids:', len(rem_ids))
d2 = open(SRC, 'rb').read(); o2 = 8; ids2 = []
while o2 < len(d2):
    rid, = struct.unpack('<I', d2[o2:o2+4]); o2 += 4
    l, = struct.unpack('<I', d2[o2:o2+4]); o2 += 4
    ids2.append(rid); o2 += l
assert ids2 == [r for r, _ in recs], 'id order changed!'
print('verify: ids/order/counts intact, end-exact')
print('10 sample written rows (bytes = visual order convention):')
for rid in list(trans)[:10]:
    orig = dict((r, t) for r, t in labels + sentences).get(rid, '?')
    print(f'  {rid}: {orig[:44]!r} -> {trans[rid].decode("tis-620")[:44]}')
print('BATCH_DONE')

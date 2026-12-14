# -*- coding: utf-8 -*-
"""FAMOH Thai translation engine v2 — 2015 EP4 game strings.
Rules: lexicon longest-match -> "X of Y" -> head+modifier flip (Thai compound,
no spaces) -> syllable transliteration for proper-noun residue. Output must be
fully Thai or None (remainder list). Preserves %s/%d/numbers/punctuation.
"""
import re

# ---------- game-world proper nouns (manual, high quality) ----------
NOUNS = {
 "Titan": "ไททัน", "Merac": "เมอแรกค์", "Dratan": "ดราตัน", "Raven": "เรเวน",
 "Lunasis": "ลูนาซิส", "Velpist": "เวลพิสต์", "Elias": "เอเลียส", "Juno": "จูโน่",
 "Geres": "เกเรส", "Baran": "บารัน", "Gerel": "เกเรล", "Rowel": "โรเวล",
 "Vladimir": "วลาดิเมียร์", "Astraea": "แอสทีเรีย", "Kanban": "คันบัน",
 "Ladias": "ราดิอัส", "Cantabil": "คันตาบิล", "Bulcan": "บุลแคน", "Rafflesia": "ราฟเฟลเซีย",
 "Mina": "มีน่า", "Roco": "โรโค่", "Noel": "โนเอล", "Santa": "ซานต้า",
 "Candy": "แคนดี้", "Snowman": "ตุ๊กตาหิมะ", "Goblin": "ก๊อบลิน", "Troll": "โทรลล์",
 "Austrian": "ออสเตรีย", "Austria": "ออสเตรีย", "Lunasisar": "ลูนาซิซาร์",
 "Shadow": "เงา", "Chronos": "โครนอส", "Amon": "อามอน", "Giran": "จีรัน",
 "Herse": "เฮอร์เซ่", "Lupia": "ลูเปีย", "Sopan": "โซพัน", "Tranan": "ทรานัน",
 "Dratanian": "ดราตาเนียน", "Eucar": "ยูคาร์", "Gale": "เกล", "Hakan": "ฮาคัน",
 "Rudan": "รูดัน", "Kelpie": "เคลปี้", "Sylph": "ซิลฟ์", "Undine": "อันดีน",
 "Salamander": "ซาลาแมนเดอร์", "Gnome": "โนม", "Ifrit": "อิฟริต",
 "Valkyrie": "วาลคีรี่", "Fenrir": "เฟนริร์", "Jormungandr": "จอร์มุนกันเดอร์",
 "Ragnarok": "แร็กนาร็อก", "Odin": "โอดิน", "Loki": "โลกิ", "Thor": "ธอร์",
 "Freya": "เฟรย่า", "Heimdall": "ไฮม์ดัลล์", "Baldr": "บัลเดอร์",
 "Sigrun": "ซิกรุน", "Hel": "เฮล", "Nidhogg": "นิดฮอกก์", "Yggdrasil": "อิกดราซิล",
 "Poring": "พอริ่ง", "Novice": "โนวิส", "Prontera": "พรอนเทร่า",
 "Glast Heim": "กลาสท์ไฮม์", "Payon": "พายอน", "Morocc": "โมรอค",
 "Aldebaran": "อัลเดบารัน", "Alberta": "อัลเบอร์ต้า", "Izlude": "อิซลูด",
 "Comodo": "โคโมโด", "Einbech": "ไอน์เบค", "Hugel": "ฮิวเกล", "Lighthalzen": "ไลท์ฮาลเซน",
 "Veins": "เวนส์", "Rachel": "ราเชล", "Abyss": "เหว", "Chaos": "เคออส",
 "Iris": "ไอริส", "Aria": "อาเรีย", "Lithia": "ลิเทีย", "Tania": "ทาเนีย",
 "Sora": "โซระ", "Rin": "ริน", "Yuki": "ยูกิ", "Hana": "ฮานะ",
 "Mermaid": "นางเงือก", "Kraken": "คราเคน", "Leviathan": "ลีเวียธาน",
 "Bahamut": "บาฮามุท", "Typhon": "ไทฟอน", "Chimera": "คิเมร่า", "Hydra": "ไฮดรา",
 "Cerberus": "เซอร์เบอรัส", "Minotaur": "มิโนทอร์", "Centaur": "เซนทอร์",
 "Harpy": "ฮาร์ปี้", "Gargoyle": "การ์กอยล์", "Griffin": "กริฟฟิน",
 "Sphinx": "สฟิงซ์", "Cyclops": "ไซคลอปส์", "Basilisk": "บาซิลิสก์",
 "Werewolf": "มนุษย์หมาป่า", "Dullahan": "ดัลลาฮัน", "Banshee": "แบนชี",
 "Lich": "ลิช", "Reaper": "ยมทูต", "Specter": "สเปกเตอร์", "Wraith": "เรธ",
 "Golem": "โกเลม", "Gargoyle": "การ์กอยล์", "Treant": "ทรีแอนต์",
 "Elder": "อาวุโส", "Ancient": "โบราณ",
}

# ---------- lexicon (compositional terms) ----------
TERMS = {
 "Chain Mail": "เกราะโซ่", "Plate Mail": "เกราะแผ่น", "Full Plate": "เกราะเต็มตัว",
 "Leather Armor": "เกราะหนัง", "Refining Stone": "หินเจียระไน", "Upgrade Stone": "หินอัปเกรด",
 "Great Sword": "ดาบใหญ่", "Two-Handed Sword": "ดาบสองมือ", "Battle Axe": "ขวานรบ",
 "Wing Piece": "เศษปีก", "Necklace Piece": "เศษสร้อยคอ", "Ring Piece": "เศษแหวน",
 "Costume": "ชุดคอสตูม", "Medicine": "ยารักษา", "Potion": "ยา", "Elixir": "ยาศักดิ์สิทธิ์",
 "Scroll": "ม้วนคัมภีร์", "Tome": "คัมภีร์", "Book": "คัมภีร์", "Rune": "รูน",
 "Armor": "เกราะ", "Mail": "เกราะโซ่", "Robe": "เสื้อคลุม", "Tunic": "เสื้อคลุมสั้น",
 "Vest": "เสื้อกั๊ก", "Pants": "กางเกง", "Trousers": "กางเกง", "Gloves": "ถุงมือ",
 "Gauntlets": "ถุงมือเหล็ก", "Boots": "รองเท้า", "Shoes": "รองเท้า", "Helmet": "หมวก",
 "Helm": "หมวก", "Hood": "หมวกคลุม", "Hat": "หมวก", "Mask": "หน้ากาก",
 "Shield": "โล่", "Buckler": "โล่เล็ก", "Sword": "ดาบ", "Blade": "ดาบ", "Katana": "คาตานะ",
 "Dagger": "กริช", "Axe": "ขวาน", "Mace": "กระบอง", "Hammer": "ค้อน", "Spear": "หอก",
 "Lance": "ทวน", "Bow": "ธนู", "Crossbow": "หน้าไม้", "Staff": "คทา", "Wand": "ไม้เท้า",
 "Rod": "แท่งเวท", "Orb": "ลูกแก้ว", "Arrow": "ลูกศร", "Bolt": "ลูกหน้าไม้",
 "Quiver": "แล่งธนู", "Ring": "แหวน", "Necklace": "สร้อยคอ", "Earring": "ต่างหู",
 "Belt": "เข็มขัด", "Bracelet": "กำไล", "Amulet": "เครื่องราง", "Cape": "ผ้าคลุม",
 "Cloak": "ผ้าคลุม", "Wing": "ปีก", "Wings": "ปีก", "Pauldron": "เกราะไหล่",
 "Pauldrons": "เกราะไหล่", "Greaves": "เกราะแข้ง", "Saddle": "อาน",
 "Stone": "หิน", "Gem": "อัญมณี", "Jewel": "อัญมณี", "Box": "กล่อง", "Chest": "หีบ",
 "Ticket": "ตั๋ว", "Coupon": "คูปอง", "Key": "กุญแจ", "Card": "การ์ด", "Badge": "เข็มกลัด",
 "Token": "เหรียญตรา", "Coin": "เหรียญ", "Material": "วัสดุ", "Ore": "แร่",
 "Ingot": "แท่งโลหะ", "Log": "ท่อนไม้", "Cloth": "ผ้า", "Thread": "เส้นด้าย",
 "Powder": "ผง", "Soul": "วิญญาณ", "Essence": "แก่นธาตุ", "Fragment": "เศษชิ้นส่วน",
 "Shard": "ชิ้นส่วน", "Piece": "ชิ้นส่วน", "Lure": "เหยื่อ", "Bait": "เหยื่อ",
 "Food": "อาหาร", "Herb": "สมุนไพร", "Feather": "ขนนก", "Fur": "ขนสัตว์",
 "Scale": "เกล็ด", "Bone": "กระดูก", "Skull": "กะโหลก", "Blueprint": "พิมพ์เขียว",
 "Formula": "สูตร", "Map": "แผนที่", "Pet": "สัตว์เลี้ยง", "Egg": "ไข่",
 "Flag": "ธง", "Banner": "ธง", "Lamp": "ตะเกียง", "Torch": "คบเพลิง", "Rope": "เชือก",
 "Tent": "เต็นท์", "Harp": "พิณ", "Drum": "กลอง", "Flute": "ขลุ่ย",
 "Instrument": "เครื่องดนตรี", "Leather": "หนัง", "Chain": "โซ่", "Plate": "เหล็กแผ่น",
 "Iron": "เหล็ก", "Steel": "เหล็กกล้า", "Bronze": "สำริด", "Silver": "เงิน",
 "Gold": "ทอง", "Golden": "ทองคำ", "Platinum": "แพลทินัม", "Mithril": "มิธริล",
 "Mythril": "มิธริล", "Wooden": "ไม้", "Wood": "ไม้", "Crystal": "คริสตัล",
 "Obsidian": "โอบซิเดียน", "Ruby": "ทับทิม", "Sapphire": "ไพลิน", "Emerald": "มรกต",
 "Diamond": "เพชร", "Topaz": "โทแพซ", "Opal": "โอปอล", "Jade": "หยก",
 "Dragon": "มังกร", "Demon": "ปีศาจ", "Devil": "ปีศาจ", "Angel": "เทวดา",
 "Ghost": "ผี", "Spirit": "วิญญาณ", "Shadow": "เงา", "Dark": "ความมืด",
 "Light": "แสง", "Holy": "ศักดิ์สิทธิ์", "Evil": "ชั่วร้าย", "Cursed": "ต้องคำสาป",
 "Broken": "ชำรุด", "Rusted": "เป็นสนิม", "Sharp": "คม", "Heavy": "หนัก",
 "Swift": "ว่องไว", "Rare": "หายาก", "Unique": "พิเศษ", "Elite": "ชั้นยอด",
 "Superior": "ยอดเยี่ยม", "Fine": "ดีเลิศ", "Perfect": "สมบูรณ์แบบ",
 "Master": "ปรมาจารย์", "Grand": "มหา", "Veteran": "ผู้ช่ำชอง", "Hero": "วีรบุรุษ",
 "Legend": "ตำนาน", "Legendary": "ระดับตำนาน", "Mystic": "ลึกลับ", "Magic": "เวทมนตร์",
 "Magical": "เวทมนตร์", "Enchanted": "มนตรา", "Fire": "ไฟ", "Flame": "เปลวไฟ",
 "Water": "น้ำ", "Ice": "น้ำแข็ง", "Frost": "น้ำค้างแข็ง", "Wind": "ลม",
 "Storm": "พายุ", "Thunder": "สายฟ้า", "Lightning": "สายฟ้า", "Earth": "ดิน",
 "Nature": "ธรรมชาติ", "Poison": "พิษ", "Venom": "พิษร้าย", "Blood": "เลือด",
 "Life": "ชีวิต", "Death": "ความตาย", "Mind": "จิตใจ", "Power": "พลัง",
 "Strength": "พละกำลัง", "Dexterity": "ความคล่องแคล่ว", "Intelligence": "ปัญญา",
 "Wisdom": "ปัญญา", "Charisma": "เสน่ห์", "Luck": "โชค", "Eagle": "อินทรี",
 "Falcon": "เหยี่ยว", "Hawk": "เหยี่ยว", "Wolf": "หมาป่า", "Bear": "หมี",
 "Lion": "สิงโต", "Tiger": "เสือ", "Serpent": "งูยักษ์", "Snake": "งู",
 "Spider": "แมงมุม", "Scorpion": "แมงป่อง", "Raven": "อีกา", "Crow": "อีกา",
 "Owl": "นกฮูก", "Stallion": "ม้าศึก", "Horse": "ม้า", "Unicorn": "ยูนิคอร์น",
 "Phoenix": "ฟีนิกซ์", "Giant": "ยักษ์", "Dwarf": "คนแคระ", "Elf": "เอลฟ์",
 "Orc": "ออร์ค", "Skeleton": "โครงกระดูก", "Zombie": "ซอมบี้", "Vampire": "แวมไพร์",
 "Drake": "มังกร", "Wyvern": "ไวเวิร์น", "Knight": "อัศวิน", "Mage": "นักเวท",
 "Wizard": "พ่อมด", "Archer": "นักธนู", "Healer": "นักบวช", "Thief": "โจร",
 "Assassin": "มือสังหาร", "Sorcerer": "พ่อมด", "Shaman": "ชามัน", "Monk": "นักบวช",
 "Warrior": "นักรบ", "Mercenary": "ทหารรับจ้าง", "Soldier": "ทหาร", "Guard": "ยาม",
 "Captain": "กัปตัน", "Commander": "ผู้บังคับบัญชา", "General": "นายพล",
 "King": "ราชา", "Queen": "ราชินี", "Prince": "เจ้าชาย", "Princess": "เจ้าหญิง",
 "Lord": "เจ้านาย", "Lady": "สุภาพสตรี", "Merchant": "พ่อค้า", "Trader": "พ่อค้า",
 "Shopkeeper": "เจ้าของร้าน", "Blacksmith": "ช่างตีเหล็ก", "Alchemist": "นักเล่นแร่แปรธาตุ",
 "Priest": "นักบวช", "Boss": "บอส", "Common": "ทั่วไป", "Normal": "ธรรมดา",
 "Day": "วัน", "Days": "วัน", "Week": "สัปดาห์", "Weeks": "สัปดาห์",
 "Month": "เดือน", "Months": "เดือน", "Hour": "ชั่วโมง", "Hours": "ชั่วโมง",
 "Minute": "นาที", "Minutes": "นาที", "Permanent": "ถาวร", "Event": "อีเวนต์",
 "Limited": "จำกัดเวลา", "Sale": "ลดราคา", "Gift": "ของขวัญ", "Reward": "รางวัล",
 "Prize": "รางวัล", "Set": "ชุด", "Package": "แพ็กเกจ", "Bundle": "ชุดรวม",
 "Small": "เล็ก", "Medium": "ขนาดกลาง", "Large": "ใหญ่", "Greater": "ใหญ่กว่า",
 "Minor": "เล็กน้อย", "Major": "ขนาดใหญ่", "Lesser": "น้อยกว่า",
 "Extreme": "สุดขีด", "Ultimate": "ขั้นสูงสุด", "Beginner": "ผู้เริ่มต้น",
 "Newbie": "มือใหม่", "Advanced": "ขั้นสูง", "Low": "ระดับต่ำ", "High": "ระดับสูง",
 "Top": "สูงสุด", "Best": "ดีที่สุด", "First": "ที่หนึ่ง", "Second": "ที่สอง",
 "Third": "ที่สาม", "New": "ใหม่", "Horn": "เขา", "Whistle": "นกหวีด",
 "Scroll": "ม้วนคัมภีร์", "Antidote": "ยาแก้พิษ", "Pill": "ลูกกลอน",
 "Bandage": "ผ้าพันแผล", "Tonic": "ยาชูกำลัง", "Alcohol": "สุรา", "Wine": "ไวน์",
 "Beer": "เบียร์", "Bread": "ขนมปัง", "Meat": "เนื้อ", "Fish": "ปลา",
 "Fruit": "ผลไม้", "Cake": "เค้ก", "Candy": "ลูกอม", "Cookie": "คุกกี้",
 "Chocolate": "ช็อกโกแลต", "Ice Cream": "ไอศกรีม", "Flower": "ดอกไม้",
 "Rose": "กุหลาบ", "Tulip": "ทิวลิป", "Seed": "เมล็ด", "Root": "ราก",
 "Bottle": "ขวด", "Jar": "โหล", "Bag": "ถุง", "Pouch": "ถุงผ้า", "Sack": "กระสอบ",
 "Scroll Case": "กระบอกม้วนคัมภีร์", "Ring Box": "กล่องแหวน",
 "Fireworks": "พลุ", "Balloon": "ลูกโป่ง", "Toy": "ของเล่น", "Doll": "ตุ๊กตา",
 "Crown": "มงกุฎ", "Tiara": "เทียร่า", "Halo": "รัศมี", "Gemstone": "อัญมณี",
 "Powder": "ผง", "Dust": "ฝุ่น", "Sand": "ทราย", "Ash": "เถ้า", "Lava": "ลาวา",
 "Magma": "แมกมา", "Crystal Shard": "เศษคริสตัล", "Magic Powder": "ผงเวทมนตร์",
 "Holy Water": "น้ำศักดิ์สิทธิ์", "Cursed Water": "น้ำต้องคำสาป",
 "Moonlight": "แสงจันทร์", "Starlight": "แสงดาว", "Sunlight": "แสงอาทิตย์",
}

HEADS = {k: v for k, v in TERMS.items() if k in {
 "Armor","Mail","Chain Mail","Plate Mail","Full Plate","Leather Armor","Robe","Tunic","Vest",
 "Pants","Trousers","Gloves","Gauntlets","Boots","Shoes","Helmet","Helm","Hood","Hat","Mask",
 "Shield","Buckler","Sword","Blade","Great Sword","Two-Handed Sword","Katana","Dagger","Axe",
 "Battle Axe","Mace","Hammer","Spear","Lance","Bow","Crossbow","Staff","Wand","Rod","Orb",
 "Arrow","Bolt","Quiver","Ring","Necklace","Earring","Belt","Bracelet","Amulet","Cape","Cloak",
 "Wing","Wings","Pauldron","Pauldrons","Greaves","Saddle","Stone","Refining Stone","Upgrade Stone",
 "Gem","Jewel","Box","Chest","Ticket","Coupon","Key","Card","Badge","Token","Coin","Ore","Ingot",
 "Log","Cloth","Thread","Powder","Soul","Essence","Fragment","Shard","Piece","Lure","Bait","Food",
 "Herb","Feather","Fur","Scale","Bone","Skull","Blueprint","Formula","Map","Pet","Egg","Flag",
 "Banner","Lamp","Torch","Rope","Tent","Harp","Drum","Flute","Instrument","Potion","Medicine",
 "Elixir","Scroll","Tome","Book","Rune","Costume","Wing Piece","Necklace Piece","Ring Piece",
 "Horn","Whistle","Antidote","Pill","Bandage","Tonic","Bottle","Jar","Bag","Pouch","Sack",
 "Crown","Tiara","Halo","Gemstone","Seed","Root","Flower","Rose","Tulip","Toy","Doll",
 "Fireworks","Balloon","Cake","Candy","Cookie","Chocolate","Ice Cream","Bread","Meat","Fish",
 "Fruit","Alcohol","Wine","Beer",
}}

MOD_JUNK = {"of", "the", "a", "an", "and", "for", "with"}
EXTRA = {
 "Item": "ไอเทม", "Weapon": "อาวุธ", "Armor Trader": "พ่อค้าเกราะ", "Premium": "พรีเมียม", "Service": "บริการ", "Domination": "การปกครอง",
 "Protection": "การป้องกัน", "Enhancement": "การเสริมพลัง", "Recovery": "การฟื้นฟู",
 "Regeneration": "การฟื้นคืน", "Absorption": "การดูดซับ", "Resistance": "การต้านทาน",
 "Attack": "การโจมตี", "Defense": "การป้องกัน", "Speed": "ความเร็ว", "Accuracy": "ความแม่นยำ",
 "Evasion": "การหลบหลีก", "Critical": "คริติคอล", "Damage": "ความเสียหาย", "Health": "พลังชีวิต",
 "Mana": "มานา", "Stamina": "ความอึด", "Experience": "ประสบการณ์", "Skill": "ทักษะ",
 "Spell": "เวทมนตร์", "Level": "เลเวล", "Rank": "อันดับ",
 "Point": "คะแนน", "Score": "คะแนน", "Fund": "กองทุน",
 "Storage": "คลังเก็บของ", "Warehouse": "โกดัง", "Inventory": "ช่องเก็บของ",
 "Slot": "ช่อง", "Quest": "เควสต์", "Mission": "ภารกิจ", "Task": "งาน", "Hunt": "การล่า",
 "War": "สงคราม", "Battle": "การรบ", "Siege": "การปิดล้อม", "Castle": "ปราสาท",
 "Fortress": "ป้อมปราการ", "Tower": "หอคอย", "Dungeon": "ดันเจี้ยน", "Cave": "ถ้ำ",
 "Forest": "ป่า", "Desert": "ทะเลทราย", "Mountain": "ภูเขา", "River": "แม่น้ำ",
 "Lake": "ทะเลสาบ", "Sea": "ทะเล", "Island": "เกาะ", "Village": "หมู่บ้าน",
 "Town": "เมือง", "City": "เมือง", "Capital": "เมืองหลวง", "Kingdom": "อาณาจักร",
 "Empire": "จักรวรรดิ", "Continent": "ทวีป", "World": "โลก", "Realm": "อาณาเขต",
 "Guild": "กิลด์", "Alliance": "พันธมิตร", "Clan": "แคลน", "Party": "ปาร์ตี้",
 "Member": "สมาชิก", "Leader": "หัวหน้า", "Apprentice": "เด็กฝึกงาน",
 "Expert": "ผู้เชี่ยวชาญ", "Achievement": "ความสำเร็จ",
 "Collection": "คอลเลกชัน", "Album": "อัลบั้ม", "Honor": "เกียรติยศ", "Fame": "ชื่อเสียง",
 "Title": "ฉายา", "Name": "ชื่อ", "Mark": "เครื่องหมาย", "Sign": "ป้าย",
 "Notice": "ประกาศ", "Announcement": "ประกาศ", "Festival": "เทศกาล",
 "Holiday": "วันหยุด", "Celebration": "การเฉลิมฉลอง", "Surprise": "เซอร์ไพรส์",
 "Bonus": "โบนัส", "Buff": "บัฟ", "Debuff": "ดีบัฟ", "Effect": "เอฟเฟกต์",
 "Aura": "ออร่า", "Enchant": "การร่ายมนตร์", "Upgrade": "การอัปเกรด",
 "Refine": "การเจียระไน", "Craft": "การคราฟต์", "Combine": "การผสม", "Socket": "ช่องเสียบ",
 "Option": "ออปชัน", "Stat": "ค่าสถานะ", "Attribute": "คุณสมบัติ", "Element": "ธาตุ",
}
TERMS.update(EXTRA)

# syllable transliteration for proper nouns
_DIG = [("ch","ช"),("sh","ช"),("th","ท"),("ph","ฟ"),("kh","ค"),("ck","ค"),("ng","ง"),
        ("qu","คว"),("ee","อี"),("oo","อู"),("ai","ไอ"),("ay","เอ"),("ou","อู"),
        ("ow","เอา"),("ea","อี"),("ie","อี"),("ei","เอ"),("ar","อาร์"),("er","เออร์"),
        ("ir","เออร์"),("or","ออร์"),("ur","เออร์")]
_CV = {'a':'า','e':'เ','i':'ิ','o':'โ','u':'ุ'}
_INI = {'b':'บ','c':'ค','d':'ด','f':'ฟ','g':'ก','h':'ห','j':'จ','k':'ค','l':'ล',
        'm':'ม','n':'น','p':'ป','q':'ค','r':'ร','s':'ส','t':'ท','v':'ว','w':'ว',
        'x':'ก','y':'ย','z':'ซ'}

_PREPOSED = {'เ':'เ', 'แ':'แ', 'โ':'โ', 'ใ':'ใ', 'ำ':'ำ'}

def translit(word):
    w = word.lower().replace("'", "")
    if not w:
        return None
    for cand in (word, word.rstrip("'s"), word[:-2] if word.endswith("'s") else None, w):
        if cand and cand in NOUNS:
            return NOUNS[cand]
    if w in NOUNS:
        return NOUNS[w]
    out = []
    i = 0
    while i < len(w):
        if w[i].isdigit():
            out.append(w[i]); i += 1; continue
        matched = False
        for d, th in _DIG:
            if w.startswith(d, i):
                out.append(th); i += len(d); matched = True; break
        if matched:
            continue
        c = w[i]
        if c in _CV:
            if not out:
                out.append({'a':'อา','e':'เอ','i':'อิ','o':'โอ','u':'อุ'}[c])
            elif c == 'e':
                out.insert(max(len(out)-1, 0), 'เ')   # visual order: เ precedes consonant
            elif c == 'o':
                out.insert(max(len(out)-1, 0), 'โ')  # visual order
            else:
                out.append({'a':'า','i':'ี','u':'ู'}[c])
            i += 1
            continue
        if c in _INI:
            out.append(_INI[c]); i += 1; continue
        i += 1
    s = ''.join(out)
    return s if s else None

def join_thai(parts):
    """Join Thai word parts into natural compounds (no spaces), keep 'แห่ง' spaced."""
    out = ''
    for p in parts:
        if not p:
            continue
        if p.startswith('แห่ง'):
            out += ' ' + p
        elif not out:
            out = p
        else:
            out += p
    return out

def translate_phrase(text):
    s = text.strip()
    if not s:
        return ""
    # language-neutral core?
    if re.fullmatch(r'[\d\s%().+\-/:,%s%d]*', s):
        return s
    # parenthetical prefix: (Event) X -> (อีเวนต์) X
    pre, rest = '', s
    pm = re.match(r'^(\([^)]*\))\s*(.*)$', s)
    if pm:
        inner = pm.group(1)[1:-1].strip()
        ti = translate_phrase(inner)
        if ti is None:
            return None
        pre = '(' + ti + ') '
        rest = pm.group(2)
        if not rest.strip():
            return pre.strip()
    # duration suffix: 1Day / 30Days / 2Hours
    suf = ''
    dm = re.match(r'^(.*?)[\s\-]*(\d+)\s*(Day|Days|Hour|Hours|Week|Weeks|Month|Months|Minute|Minutes)(s?)$', rest.strip(), re.I)
    if dm:
        rest2, num, unit = dm.group(1).strip(), dm.group(2), dm.group(3).capitalize()
        u = TERMS.get(unit) or TERMS.get(unit.rstrip('s')) or None
        if u:
            suf = ' ' + num + ' ' + u
            rest = rest2
    # numeric prefix +N
    npfx = ''
    nm = re.match(r'^([+\-]?\d+[+\-]?)\s+(.*)$', rest)
    if nm:
        npfx = nm.group(1) + ' '
        rest = nm.group(2)
    # duration prefix: 30Days Premium ... -> ... 30 วัน
    dm2 = re.match(r'^(\d+)\s*(Day|Days|Hour|Hours|Week|Weeks|Month|Months|Minute|Minutes)\s+(.*)$', rest.strip(), re.I)
    if dm2 and not suf:
        u = TERMS.get(dm2.group(2).capitalize()) or TERMS.get(dm2.group(2).capitalize().rstrip('s'))
        if u:
            suf = ' ' + dm2.group(1) + ' ' + u
            rest = dm2.group(3)
    # X of Y / of the Y
    mm = re.match(r'^(.*?)\s+of\s+(?:the\s+)?(.+)$', rest)
    if mm:
        ht = translate_phrase(mm.group(1))
        ot = translate_phrase(mm.group(2))
        if ht and ot:
            return pre + npfx + ht + 'แห่ง' + ot + suf
    # tokenize words AND standalone numbers (numbers survive as-is)
    words = re.findall(r"[A-Za-z][A-Za-z'\-]*|\d+", rest)
    content = [w for w in words if re.match(r'[A-Za-z]', w)]
    if not content:
        core = rest.strip()
        return (pre + npfx + (core if core else '') + suf) if (core or suf) else None
    TITLES = {"Merchant","Trader","King","Queen","Prince","Princess","Captain",
              "Commander","General","Lord","Lady","Priest","Blacksmith","Alchemist",
              "Shopkeeper","Guard","Soldier","Mercenary","Warrior","Knight"}
    # exact full-phrase
    joined = ' '.join(content)
    if joined in TERMS:
        return pre + npfx + TERMS[joined] + suf
    if joined in NOUNS:
        return pre + npfx + NOUNS[joined] + suf
    # title-pivot apposition: [class][Title][name] -> Title+class+name
    tidx = next((k for k, w in enumerate(content) if w in TITLES), None)
    if tidx is not None:
        def wtrans(w):
            if w in TERMS: return TERMS[w]
            if w in NOUNS: return NOUNS[w]
            return translit(w)
        title_th = wtrans(content[tidx])
        pre_th = [wtrans(w) for w in reversed(content[:tidx])]
        post_th = [wtrans(w) for w in content[tidx+1:]]
        if any(x is None for x in pre_th + post_th):
            return None
        return pre + npfx + title_th + ''.join(pre_th) + ''.join(post_th) + suf
    head, mods = None, []
    title_first = content and content[0] in TITLES
    i = 0
    while i < len(words):
        w = words[i]
        if re.match(r'\d', w):
            mods.append(' ' + w); i += 1; continue
        two = ' '.join(content[max(0,len([x for x in mods if re.match(r'[A-Za-z]',x)])):][:2])  # unused
        wclean = w[:-2] if w.lower().endswith("'s") else w
        if i + 1 < len(words):
            two2 = wclean + ' ' + words[i+1]
            if two2 in HEADS and head is None and not title_first:
                head = HEADS[two2]; i += 2; continue
            if two2 in NOUNS:
                mods.append(NOUNS[two2]); i += 2; continue
            if two2 in TERMS:
                mods.append(TERMS[two2]); i += 2; continue
        if w.lower() in MOD_JUNK:
            i += 1; continue
        if wclean in HEADS and head is None and not title_first:
            head = HEADS[wclean]; i += 1; continue
        if wclean in NOUNS:
            mods.append(NOUNS[wclean]); i += 1; continue
        if wclean in TERMS:
            mods.append(TERMS[wclean]); i += 1; continue
        t = translit(wclean)
        if t is None:
            return None
        mods.append(t); i += 1
    if head is None:
        if title_first:
            if not mods:
                return None
            return pre + npfx + ''.join(mods) + suf
        if not mods:
            return None
        nums = [m for m in mods if m.strip().isdigit()]
        mods = [m for m in mods if not m.strip().isdigit()]
        if not mods:
            return pre + npfx + ' '.join(nums) + suf
        head = mods.pop()   # English [mod][head] -> Thai head-first
        mods = mods + nums
    return pre + npfx + ''.join([head] + mods) + suf

def translate_name(text):
    try:
        t = translate_phrase(text)
    except Exception:
        return None
    if t is None:
        return None
    if re.search(r'[\u0E00-\u0E7F]', t):
        return t
    if re.fullmatch(r'[\d\s%().+\-/:,%s%d]*', text.strip() or ''):
        return text
    return None

if __name__ == '__main__':
    for t in ["Leather Armor","Titan Potion","+10 Platinum Refining Stone 1Day",
              "Sword of the Eagle","(Event) Medium Medicine","Werewolf",
              "Merchant Geres","Austrian Flag","Greater Fire Elixir","Elder Drake",
              "Vladimir's Horn of Domination","Merchant Baran","New Item 640056",
              "30Days Premium Service"]:
        print(repr(t), '->', repr(translate_name(t)))

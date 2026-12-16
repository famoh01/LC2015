#!/usr/bin/env python3
"""Extract table/column usage from server source -> schema_boot.sql.

One-shot generator for the CI full-boot test: reconstructs CREATE TABLE
statements from the SQL the code itself issues (SELECT/INSERT/UPDATE/WHERE
identifiers). Types are intentionally loose (MySQL coerces); the goal is
query-shape compatibility, not production fidelity.
"""
import os
import re
import sys
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, ".github", "scripts", "schema_boot.sql")

SQL_EXT = (".cpp", ".h", ".c", ".hpp")

# --- collect SQL string literals -------------------------------------------
LIT = re.compile(r'"((?:[^"\\]|\\.)*)"')

ADJ = re.compile(r'"(?:[^"\\]|\\.)*"(?:\s*\+?\s*"(?:[^"\\]|\\.)*")*')

def literals(text):
    # merge adjacent "..." + "..." runs so aliases/tables stay in one chunk
    for m in ADJ.finditer(text):
        raw = m.group(0)
        parts = re.findall(r'"((?:[^"\\]|\\.)*)"', raw)
        s = "".join(parts)
        yield s.replace('\\"', '"').replace("\\n", " ").replace("\\t", " ")

TABLE_RE = re.compile(r"\b(?:from|into|update|table)\s+`?(t_[a-zA-Z0-9_]+)`?", re.I)
SELECT_RE = re.compile(r"\bselect\s+(.*?)\s+from\s+`?(t_[a-zA-Z0-9_]+)`?", re.I | re.S)
INSERT_RE = re.compile(r"\binsert\s+into\s+`?(t_[a-zA-Z0-9_]+)`?\s*\(([^)]*)\)", re.I)
# insert into t select ... (no column list) -> target arity = top-level commas+1
INSERT_SEL_RE = re.compile(r"\binsert\s+into\s+`?(t_[a-zA-Z0-9_]+)`?\s+select\b([^;]*)", re.I)
UPDATE_RE = re.compile(r"\bupdate\s+`?(t_[a-zA-Z0-9_]+)`?\s+set\s+(.*?)(?:\bwhere\b|$)", re.I | re.S)
# t_x.col references (WHERE / expressions)
DOTCOL_RE = re.compile(r"\b(t_[a-zA-Z0-9_]+)\s*\.\s*([a-zA-Z_][a-zA-Z0-9_]*)")
# alias.col references: map alias -> table first
FROM_ALIAS_RE = re.compile(
    r"\b(?:from|join|,)\s+`?(t_[a-zA-Z0-9_]+)`?(?:\s+(?:as\s+)?([a-zA-Z_][a-zA-Z0-9_]*))?",
    re.I)
ALIASCOL_RE = re.compile(r"\b([a-zA-Z_][a-zA-Z0-9_]*)\s*\.\s*([a-zA-Z_][a-zA-Z0-9_]*)")
TABLEISH = set()  # filled later with known table names per pass
# bare column tokens in SELECT lists
IDENT = re.compile(r"^[a-zA-Z_][a-zA-Z0-9_]*$")

def split_select_list(expr):
    cols = []
    depth = 0
    cur = ""
    for ch in expr:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        if ch == "," and depth == 0:
            cols.append(cur.strip())
            cur = ""
        else:
            cur += ch
    if cur.strip():
        cols.append(cur.strip())
    out = []
    for c in cols:
        c = c.strip()
        if not c:
            continue
        # only strip an alias when the item actually has whitespace / AS
        if IDENT.match(c):
            out.append(c)
            continue
        m = re.match(r"^(?:`?([a-zA-Z_][a-zA-Z0-9_]*)`?)\s+(?:as\s+)?([a-zA-Z_][a-zA-Z0-9_]*)$", c, re.I)
        if m:
            out.append(m.group(1))
    return out

def split_set_list(expr):
    cols = []
    depth = 0
    cur = ""
    for ch in expr:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        if ch == "," and depth == 0:
            cols.append(cur.strip())
            cur = ""
        else:
            cur += ch
    if cur.strip():
        cols.append(cur.strip())
    out = []
    for c in cols:
        m = re.match(r"^`?([a-zA-Z_][a-zA-Z0-9_]*)`?\s*=", c)
        if m:
            out.append(m.group(1))
    return out

FILE_TABLES = {
    "APetProto.cpp": ["t_attack_pet", "t_attack_pet_ev", "t_attack_pet_exp",
                      "t_attack_pet_ai", "t_attack_pet_inven"],
    "Reward.cpp": ["t_reward_head", "t_reward_data"],
    "DropItem.cpp": ["t_drop_item_head", "t_drop_item_data"],
    "Option.cpp": ["t_option"],
    "RareOptionProto.cpp": ["t_rareoption"],
    "NPCProto.cpp": ["t_npc", "t_npc_dropjob", "t_npc_drop_all", "t_npc_dropraid"],
    "LuckyDrawBox.cpp": ["t_luckydrawbox", "t_luckydrawNeed", "t_luckydrawResult"],
    "RaidData.cpp": ["t_raid_object_data", "t_raid_data", "t_raid_zone_data",
                     "t_raid_object_list", "t_trigger_saveinfo"],
    "TrigerSet.cpp": ["t_trigger_set"],
    "eventAutomation.cpp": ["t_event"],
    "MonsterMercenary.cpp": ["t_monster_mercenary", "t_monster_mercenary_ex"],
    "Zone.cpp": ["t_zonedata", "t_shop", "t_npc_regen", "t_speed_zone"],
    "MonsterCombo.cpp": ["t_missioncase", "t_npc_regen_combo", "t_penalty"],
    "ExtremeCube.cpp": ["t_npc_cube", "t_npc_regen_cube", "t_regdate"],
    "Affinity.cpp": ["t_affinity", "t_affinity_work", "t_affinity_npc"],
    "DratanCastle.cpp": ["t_castle_guard", "t_castle_tower"],
    "WarCastle.cpp": ["t_castle"],
    "TitleSystem.cpp": ["t_title"],
    "JewelData.cpp": ["t_jewel_data"],
    "SSkill.cpp": ["t_special_skill"],
    "Quest.cpp": ["t_quest"],
    "Skill.cpp": ["t_magic", "t_magiclevel", "t_skill"],
    "SetItemProto.cpp": ["t_set_item"],
    "Factory.cpp": ["t_factory_item"],
    "LacaRette.cpp": ["t_lacarette"],
}

tables = defaultdict(set)          # exact-case table name -> columns
case_map = {}                      # lower -> exact (first seen wins)

def exact(name):
    return case_map.get(name.lower(), name.lower())

# C++ FindField is case-SENSITIVE; MySQL metadata returns DEFINED case ->
# preserve first-seen spelling exactly (dedupe case-insensitively)
col_seen = {}

def addcol(t, col):
    if not col or col == "*":
        return
    seen = col_seen.setdefault(t, {})
    key = col.lower()
    if key in seen:
        return
    seen[key] = col
    tables[t].add(col)
arity = defaultdict(set)  # table -> required column counts (insert-select)
files_scanned = 0

for dirpath, dirnames, filenames in os.walk(ROOT):
    dirnames[:] = [d for d in dirnames if d not in (".git", "node_modules", "__pycache__")]
    for fn in filenames:
        if not fn.endswith(SQL_EXT):
            continue
        path = os.path.join(dirpath, fn)
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as f:
                text = f.read()
        except OSError:
            continue
        files_scanned += 1
        # merge adjacent string literals roughly: just scan the whole text
        for lit in literals(text):
            for m in TABLE_RE.finditer(lit):
                _t = m.group(1)
                _ex = case_map.setdefault(_t.lower(), _t)
                tables[_ex]  # ensure table exists
            # loader-file harvest: every a_* literal in these files is a column
            _base = os.path.basename(fn)
            for _tbl in FILE_TABLES.get(_base, ()):
                for tok in re.findall(r"\ba_[a-zA-Z0-9_]+\b", lit):
                    addcol(_tbl, tok)
            # alias -> table map for this literal
            alias_map = {}
            for m in FROM_ALIAS_RE.finditer(lit):
                tbl = m.group(1).lower()
                al = m.group(2)
                if al and al.lower() not in ("select", "where", "group", "order", "left", "right", "inner", "outer", "join", "on", "set", "values"):
                    alias_map[al.lower()] = tbl
            for m in ALIASCOL_RE.finditer(lit):
                al = m.group(1).lower()
                col = m.group(2).lower()
                if al in alias_map and col not in ("*",):
                    addcol(exact(alias_map[al]), col)
            # single-table query: bare a_* tokens are columns of that table
            _tbls = [m.group(1) for m in TABLE_RE.finditer(lit)]
            _uniq = list(dict.fromkeys(t.lower() for t in _tbls))
            if len(_uniq) == 1:
                _t = exact(_uniq[0])
                for tok in re.findall(r"\b[a-zA-Z][a-zA-Z0-9_]*\b", lit):
                    if tok.lower() == _t.lower() or tok.lower() in case_map:
                        continue  # skip table names
                    addcol(_t, tok)
            for m in INSERT_SEL_RE.finditer(lit):
                t = exact(m.group(1))
                expr = m.group(2)
                # count top-level commas before any trailing FROM/WHERE clause
                depth = 0
                n = 1
                for ch in expr:
                    if ch == "(":
                        depth += 1
                    elif ch == ")":
                        depth -= 1
                    elif ch == "," and depth == 0:
                        n += 1
                # cap runaway (multi-statement junk)
                if n <= 64:
                    arity.setdefault(t, set()).add(n)
            for m in SELECT_RE.finditer(lit):
                t = exact(m.group(2))
                for c in split_select_list(m.group(1)):
                    addcol(t, c)
            for m in INSERT_RE.finditer(lit):
                t = exact(m.group(1))
                for c in m.group(2).split(","):
                    c = c.strip().strip("`")
                    if IDENT.match(c):
                        addcol(t, c)
            for m in UPDATE_RE.finditer(lit):
                t = exact(m.group(1))
                for c in split_set_list(m.group(2)):
                    addcol(t, c)
            for m in DOTCOL_RE.finditer(lit):
                addcol(exact(m.group(1)), m.group(2))

# --- type guessing ----------------------------------------------------------
INT_NAME = re.compile(r"(index|idx|count|num|no$|^no|point|level|exp|rate|prob|price|money|cash|point|flag|type|kind|grade|step|slot|pos|state|status|enable|disable|limit|max|min|total|value|delay|time$|date$|year|month|day|hour|minute|second|zone|server|port|hp|mp|atk|def|str|int|dex|con|wis| Luk|gender|job|class|race|region|guild|char|user|item|npc|monster|skill|quest|qty|amount|count)", re.I)
DATE_NAME = re.compile(r"(date$|time$|_at$|update$)", re.I)


TYPE_FORCE = {
    "a_next_war_time": "INT NOT NULL DEFAULT 0",   # code writes unix %d (WarCastle)
    "a_last_war_time": "INT NOT NULL DEFAULT 0",   # code writes unix %d (WarCastle)
}


def col_type(name):
    if name in TYPE_FORCE:
        return TYPE_FORCE[name]
    if DATE_NAME.search(name):
        return "DATETIME DEFAULT NULL"
    if INT_NAME.search(name) or name.endswith("_idx") or name.endswith("_idx".upper()) or re.search(r"(index|idx|count|num)$", name, re.I):
        return "INT NOT NULL DEFAULT 0"
    return "VARCHAR(255) NOT NULL DEFAULT ''"

# --- catalog tables: select * from t_catalog_%d (GAMEID=1) --------------------
CATALOG_COLS = {
    "a_ctid", "a_ctname", "a_type", "a_subtype", "a_category",
    "a_cash", "a_flag", "a_mileage", "a_enable", "a_index",
}
tables["t_catalog"].update(CATALOG_COLS)
tables["t_catalog_hardcore"].update(CATALOG_COLS)

# --- numbered table families (t_questdata%02d etc.) --------------------------
NUMBERED = ["t_friend", "t_gift", "t_inven", "t_pddata", "t_questdata", "t_quickslot", "t_stash"]
for fam in NUMBERED:
    src = case_map.get(fam, fam)
    if src in tables and tables[src]:
        for i in range(100):
            tables[f"{fam}{i:02d}"] = set(tables[src])

for i in range(10):
    tables[f"t_catalog_{i}"] = set(tables["t_catalog"])
# t_ct_item_%d (GAMEID) - catalog package contents
if "t_ct_item" in tables:
    for i in range(10):
        tables[f"t_ct_item_{i}"] = set(tables["t_ct_item"])
    tables["t_ct_item_hardcore"] = set(tables["t_ct_item"])

# --- known-critical columns (startup queries) --------------------------------
OVERRIDE = {
    "t_clientversion": {"a_min", "a_max"},
    # built via #define ITEM_NAME_FIELD / NPC_NAME_FIELD (Config_Localize_USA.h)
    # NPC loader dynamic GetRecs: a_item_%d etc (MAX_NPC_DROPITEM=20,
    # MAX_NPC_PRODUCT=5, MAX_NPC_SKILL=4) + USA name field
    "t_npc": {
        "a_name_usa",
        *[f"a_item_{i}" for i in range(20)],
        *[f"a_item_percent_{i}" for i in range(20)],
        *[f"a_jewel_{i}" for i in range(20)],
        *[f"a_jewel_percent_{i}" for i in range(20)],
        *[f"a_product{i}" for i in range(5)],
        *[f"a_skill{i}" for i in range(4)],
    },
    # CItemProtoList::Load: all Item.cpp "a_*" literals + dynamic GetRec names
    "t_item": sorted({
        "a_cash", "a_castle_war", "a_category", "a_ctid", "a_ctname",
        "a_durability", "a_enable", "a_fame", "a_flag", "a_grade", "a_index",
        "a_item_flag", "a_item_idx", "a_item_num", "a_item_plus",
        "a_job_flag", "a_level", "a_level2", "a_max_use", "a_mileage",
        "a_need_sskill", "a_need_sskill2", "a_need_sskill_level",
        "a_need_sskill_level2", "a_num_0", "a_num_1", "a_num_2", "a_num_3",
        "a_num_4", "a_rvr_grade", "a_rvr_value", "a_set_0", "a_set_1",
        "a_set_2", "a_set_3", "a_set_4", "a_subtype", "a_subtype_idx",
        "a_type", "a_type_idx", "a_wearing", "a_weight",
        "a_name_usa", "a_price",
        # a_need_item%d / a_need_item_count%d (MAX_MAKE_ITEM_MATERIAL=10)
        *[f"a_need_item{i}" for i in range(10)],
        *[f"a_need_item_count{i}" for i in range(10)],
        # a_rare_index_%d / a_rare_prob_%d (MAX_RARE_OPTION_ITEM=10)
        *[f"a_rare_index_{i}" for i in range(10)],
        *[f"a_rare_prob_{i}" for i in range(10)],
        # a_origin_variation%d (MAX_VARIATION_COUNT=6, % (i+1))
        *[f"a_origin_variation{i}" for i in range(1, 7)],
    }),
    # CZone::LoadZone remote-path GetRecs
    "t_zonedata": {"a_zone_index", "a_canusemempos", "a_cansummonpet",
                   "a_canmountpet", "a_poscount", "a_posylayer", "a_posleft",
                   "a_postop", "a_posright", "a_posbottom", "a_continent_no"},
    # DratanCastle t_castle_tower GetRecs are non-a_ columns (rowid/status)
    "t_castle_tower": {"a_zone_num", "rowid", "status"},
    # CJewelDataList::Load GetRecs (JewelData.cpp)
    "t_jewel_data": {"a_index", "a_normal_compose_neednas", "a_chaos_compose_neednas",
                     "a_normal_compose_prob", "a_chaos_compose_prob", "a_compose_normalToChaos_prob",
                     "a_normal_plus2_prob", "a_normal_plus3_prob", "a_chaos_plus2_prob",
                     "a_chaos_plus3_prob", "a_normal_minus1_prob", "a_normal_minus2_prob",
                     "a_normal_minus3_prob", "a_chaos_minus1_prob", "a_chaos_minus2_prob",
                     "a_chaos_minus3_prob"},
    # t_npc_regen_cube: seed used a_index but CREATE lacked it (import error 1054) -> force full col set
    "t_npc_regen_cube": {"a_index", "a_npcidx", "a_pos_x", "a_pos_z", "a_pos_h", "a_y_layer", "a_type"},
    # CTitleProtoList::Load GetRecs (TitleSystem.cpp)
    "t_title": {"a_index", "a_time", "a_item_index", "a_castle_num",
                *[f"a_option_index{i}" for i in range(5)],
                *[f"a_option_level{i}" for i in range(5)]},
    # CMoonStoneRewardData::Load GetRecs (Server.cpp)
    "t_moonstone_reward": {"a_type", "a_giftindex", "a_giftcount", "a_giftflag", "a_giftprob"},
}
EVENT_COLS = {"a_enable_usa", "a_extra_usa"}  # EVENT_ENABLE_FIELD / EVENT_EXTRA_FILED
for t, need in OVERRIDE.items():
    te = exact(t)
    for c in need:
        addcol(te, c)
for t in list(tables.keys()):
    if t.lower().startswith("t_event"):
        for c in EVENT_COLS:
            addcol(t, c)

lines = []
lines.append("-- schema_boot.sql -- auto-generated from server source SQL usage")
lines.append("-- purpose: CI full-boot probe (query-shape compatibility)")
lines.append("SET NAMES utf8;")
lines.append("SET sql_mode = '';")

for t in sorted(tables.keys()):
    cols = sorted(c for c in tables[t] if c)
    if not cols:
        cols = ["a_dummy"]
    # insert-select arity: pad if fewer columns than required
    if t in arity:
        need = max(arity[t])
        i = 1
        while len(cols) < need:
            cand = f"a_extra{i}"
            i += 1
            if cand not in cols:
                cols.append(cand)
        # if MORE refs than arity we keep the extras (extra cols are legal;
        # the positional insert may then fail but it is non-fatal in code)
    # prefer a_index-like PK
    pk = None
    for cand in ("a_index", "index", "a_idx", "idx", "a_id", "id"):
        if cand in cols:
            pk = cand
            break
    lines.append(f"CREATE TABLE IF NOT EXISTS `{t}` (")
    decls = []
    for c in cols:
        if c == pk:
            decls.append(f"  `{c}` INT NOT NULL AUTO_INCREMENT PRIMARY KEY")
        else:
            decls.append(f"  `{c}` {col_type(c)}")
    lines.append(",\n".join(decls))
    lines.append(") ENGINE=InnoDB DEFAULT CHARSET=utf8;")

# seed client version gate (LoadSettings: SELECT a_min, a_max FROM t_clientversion)
lines.append("INSERT IGNORE INTO `t_clientversion` (`a_min`, `a_max`) VALUES (0, 99999999);")

# seed ONLY tables whose loaders hard-fail on empty (others tolerate empty);
# junk rows crash parsers (lacarette etc.), so keep the whitelist minimal
SEED_SQL = [
    # CItemList::Load hard-fails on empty
    "INSERT IGNORE INTO `t_item` (`a_enable`) VALUES (1);",
    # CCatalogList::Load: MoveFirst on empty result -> return false
    "INSERT IGNORE INTO `t_catalog` (`a_ctid`, `a_ctname`, `a_type`, `a_category`, `a_subtype`, `a_cash`, `a_mileage`, `a_flag`, `a_enable`) VALUES (1, 'seed', 0, 0, 0, 0, 0, 0, 1);",
    "INSERT IGNORE INTO `t_catalog_1` (`a_ctid`, `a_ctname`, `a_type`, `a_category`, `a_subtype`, `a_cash`, `a_mileage`, `a_flag`, `a_enable`) VALUES (1, 'seed', 0, 0, 0, 0, 0, 0, 1);",
    "INSERT IGNORE INTO `t_catalog_hardcore` (`a_ctid`, `a_ctname`, `a_type`, `a_category`, `a_subtype`, `a_cash`, `a_mileage`, `a_flag`, `a_enable`) VALUES (1, 'seed', 0, 0, 0, 0, 0, 0, 1);",
    # CAPetProtoList: Open||MoveFirst -> false
    "INSERT IGNORE INTO `t_attack_pet` (`a_enable`) VALUES (1);",
    "INSERT IGNORE INTO `t_attack_pet_ev` (`a_pet_index`) VALUES (1);",
    "INSERT IGNORE INTO `t_attack_pet_exp` (`a_pet_index`) VALUES (1);",
    # loadReward: head needs row + per-head data row
    "INSERT IGNORE INTO `t_reward_head` (`a_reward_idx`, `a_rand_type`) VALUES (1, 0);",
    "INSERT IGNORE INTO `t_reward_data` (`a_reward_idx`) VALUES (1);",
    # loadDropData: head + per-drop data row
    "INSERT IGNORE INTO `t_drop_item_head` (`a_drop_idx`) VALUES (1);",
    "INSERT IGNORE INTO `t_drop_item_data` (`a_drop_idx`) VALUES (1);",
    # option / rare option (a_grade != -1 filter)
    "INSERT IGNORE INTO `t_option` (`a_index`) VALUES (DEFAULT);",
    "INSERT IGNORE INTO `t_rareoption` (`a_grade`) VALUES (0);",
    # NPC (a_enable=1) + per-npc children (a_npc_idx = a_index = 1)
    "INSERT IGNORE INTO `t_npc` (`a_enable`) VALUES (1);",
    "INSERT IGNORE INTO `t_npc_dropjob` (`a_npc_idx`) VALUES (1);",
    "INSERT IGNORE INTO `t_npc_drop_all` (`a_npc_idx`) VALUES (1);",
    "INSERT IGNORE INTO `t_npc_dropraid` (`a_npc_index`) VALUES (1);",
    # LuckyDrawBox (a_enable=1) + children
    "INSERT IGNORE INTO `t_luckydrawbox` (`a_enable`) VALUES (1);",
    "INSERT IGNORE INTO `t_luckydrawNeed` (`a_luckydraw_idx`) VALUES (1);",
    "INSERT IGNORE INTO `t_luckydrawResult` (`a_luckydraw_idx`) VALUES (1);",
    # jewel data t_item subqueries (JewelData.cpp:113/126): need matching type4 rows + OR a_index=5259
    "INSERT IGNORE INTO `t_item` (`a_index`, `a_type_idx`, `a_subtype_idx`, `a_num_3`, `a_rare_index_0`, `a_enable`) VALUES (5259, 4, 16, 1, 0, 1);",
    "INSERT IGNORE INTO `t_item` (`a_index`, `a_type_idx`, `a_subtype_idx`, `a_num_3`, `a_rare_index_0`, `a_enable`) VALUES (9391, 4, 22, 1, 0, 1);",
    "INSERT IGNORE INTO `t_item` (`a_index`, `a_type_idx`, `a_subtype_idx`, `a_num_3`, `a_rare_index_0`, `a_enable`) VALUES (9392, 4, 16, 1, 0, 1);",
    # jewel graded items: JEWEL_MAX_LEVEL=15 x {subtype16 normal, subtype22 chaos} + jewel pouches 17/18
    *[f"INSERT IGNORE INTO `t_item` (`a_index`, `a_type_idx`, `a_subtype_idx`, `a_num_3`, `a_rare_index_0`, `a_enable`) VALUES ({9400 + i}, 4, 16, {i + 1}, 0, 1);" for i in range(15)],
    *[f"INSERT IGNORE INTO `t_item` (`a_index`, `a_type_idx`, `a_subtype_idx`, `a_num_3`, `a_rare_index_0`, `a_enable`) VALUES ({9415 + i}, 4, 22, {i + 1}, 0, 1);" for i in range(15)],
    "INSERT IGNORE INTO `t_item` (`a_index`, `a_type_idx`, `a_subtype_idx`, `a_num_0`, `a_enable`) VALUES (9430, 2, 17, 1, 1);",
    "INSERT IGNORE INTO `t_item` (`a_index`, `a_type_idx`, `a_subtype_idx`, `a_num_0`, `a_enable`) VALUES (9431, 2, 18, 1, 1);",
    # jewel data: SELECT * FROM t_jewel_data, no data -> false
    # Auth DB: LoginServer/Connector SELECT bg_user (user_code,jumin,partner_id,create_date,passwd)
    "CREATE TABLE IF NOT EXISTS `bg_user` (`user_code` INT NOT NULL AUTO_INCREMENT, `user_id` VARCHAR(64) NOT NULL, `passwd` VARCHAR(100) NOT NULL, `jumin` VARCHAR(32) NOT NULL DEFAULT '0', `partner_id` VARCHAR(16) NOT NULL DEFAULT 'A', `create_date` DATETIME NOT NULL DEFAULT '2020-01-01 00:00:00', `chk_tester` INT NOT NULL DEFAULT 0, `enc_jumin1` VARCHAR(64) NOT NULL DEFAULT '', `enc_jumin3` VARCHAR(64) NOT NULL DEFAULT '', PRIMARY KEY (`user_code`));",
    "INSERT IGNORE INTO `bg_user` (`user_code`, `user_id`, `passwd`, `jumin`, `partner_id`, `create_date`) VALUES (1, 'testuser', 'testpass', '0000000000000000', 'A', '2020-01-01 00:00:00');",
    # t_users row for testuser (Connector line186/190 + LoginServer portal check)
    "INSERT IGNORE INTO `t_users` (`a_idname`, `a_portal_index`, `a_enable`, `a_server_num`, `a_subnum`, `a_zone_num`, `a_timestamp`, `a_regi_date`, `a_login_time`) VALUES ('testuser', 1, 1, -1, -1, -1, 0, '2020-01-01 00:00:00', '2026-01-01 00:00:00');",
    "INSERT IGNORE INTO `t_jewel_data` (`a_index`) VALUES (1);",
    # title system: SELECT t_title WHERE a_enable=1, MoveFirst -> false
    "INSERT IGNORE INTO `t_title` (`a_enable`) VALUES (1);",
    # local zones4/7: CArea::LoadNPC reads m_infoList[nonpeaceful] -> needs >=1 real non-peaceful regen row
    "INSERT IGNORE INTO `t_npc_regen` (`a_zone_num`, `a_npc_idx`, `a_pos_x`, `a_pos_z`, `a_pos_r`, `a_y_layer`, `a_regen_sec`, `a_total_num`) VALUES (4, 1, 0, 0, 0, 0, 300, 1);",
    "INSERT IGNORE INTO `t_npc_regen` (`a_zone_num`, `a_npc_idx`, `a_pos_x`, `a_pos_z`, `a_pos_r`, `a_y_layer`, `a_regen_sec`, `a_total_num`) VALUES (7, 1, 0, 0, 0, 0, 300, 1);",
    "INSERT IGNORE INTO `t_npc_regen` (`a_zone_num`, `a_npc_idx`, `a_pos_x`, `a_pos_z`, `a_pos_r`, `a_y_layer`, `a_regen_sec`, `a_total_num`) VALUES (38, 1, 0, 0, 0, 0, 300, 1);",
    # missioncase: per-case t_npc_regen_combo nrecords==0 -> false; cube nrecords==0 x3; affinity enable; dratan guard
    "INSERT IGNORE INTO `t_missioncase` (`a_enable`) VALUES (1);",
    "INSERT IGNORE INTO `t_npc_regen_combo` (`a_enable`, `a_missioncase_idx`, `a_step`) VALUES (1, 1, 1);",
    "INSERT IGNORE INTO `t_npc_cube` (`a_type`) VALUES (0);",
    "INSERT IGNORE INTO `t_npc_cube` (`a_type`) VALUES (1);",
    "INSERT IGNORE INTO `t_npc_regen_cube` (`a_index`) VALUES (DEFAULT);",
    "INSERT IGNORE INTO `t_regdate` (`a_day`, `a_time`) VALUES (1, 0);",
    "INSERT IGNORE INTO `t_affinity` (`a_enable`) VALUES (1);",
    "INSERT IGNORE INTO `t_castle_guard` (`a_zone_num`, `a_npc_idx`, `a_pos_x`, `a_pos_z`) VALUES (4, 1, 0, 0);",
    "INSERT IGNORE INTO `t_castle_tower` (`a_zone_num`) VALUES (4);",
    # zone data: LoadZone requires >=1 row (remote path cols unconditional)
    "INSERT IGNORE INTO `t_zonedata` (`a_zone_index`) VALUES (1);",
    # zone4 local: attr/height file paths (created by gen_configs) + minimal dims
    "INSERT IGNORE INTO `t_zonedata` (`a_zone_index`, `a_width`, `a_height`, `a_ylayer`, `a_attrmap`, `a_heightmap`, `a_minlevel`, `a_maxlevel`, `a_areacount`) "
    "VALUES (4, 100, 100, 1, 'data/z4.attr', 'data/z4.height', 0, 999, 1);",
    # zone25 = ZONE_EXTREME_CUBE: CreateCubeSpace needs m_countArea >= MAX_CUBESPACE(30), local
    "INSERT IGNORE INTO `t_zonedata` (`a_zone_index`, `a_width`, `a_height`, `a_ylayer`, `a_attrmap`, `a_heightmap`, `a_minlevel`, `a_maxlevel`, `a_areacount`) "
    "VALUES (25, 100, 100, 1, 'data/z25.attr', 'data/z25.height', 0, 999, 30);",
    # zone38 = ZONE_ROYAL_RUMBLE: Init() does m_area + LEVEL_TYPE_MASTER(2) -> local, areacount>=3
    "INSERT IGNORE INTO `t_zonedata` (`a_zone_index`, `a_width`, `a_height`, `a_ylayer`, `a_attrmap`, `a_heightmap`, `a_minlevel`, `a_maxlevel`, `a_areacount`) "
    "VALUES (38, 100, 100, 1, 'data/z38.attr', 'data/z38.height', 0, 999, 3);",
    # zone22 = ZONE_COMBO_DUNGEON (FindZone required by LoadSettings), remote
    "INSERT IGNORE INTO `t_zonedata` (`a_zone_index`) VALUES (22);",
    # zone7 = ZONE_MERAC: a_poscount >= 17 + 17 parseable pos tokens; local map files
    "INSERT IGNORE INTO `t_zonedata` (`a_zone_index`, `a_width`, `a_height`, `a_ylayer`, `a_attrmap`, `a_heightmap`, `a_minlevel`, `a_maxlevel`, `a_areacount`, `a_poscount`, `a_posylayer`, `a_posleft`, `a_postop`, `a_posright`, `a_posbottom`) VALUES (7, 100, 100, 1, 'data/z7.attr', 'data/z7.height', 0, 999, 1, 17, '0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0', '0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0', '0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0', '0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0', '0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0');",
    "INSERT IGNORE INTO `t_zonedata` (`a_zone_index`, `a_width`, `a_height`, `a_ylayer`, `a_attrmap`, `a_heightmap`, `a_minlevel`, `a_maxlevel`, `a_areacount`, `a_poscount`, `a_posylayer`, `a_posleft`, `a_postop`, `a_posright`, `a_posbottom`) VALUES (0, 100, 100, 1, 'data/z0.attr', 'data/z0.height', 0, 999, 1, 17, '0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0', '0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0', '0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0', '0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0', '0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0');",
    # monster mercenary: MoveFirst -> false (both ifdef variants)
    "INSERT IGNORE INTO `t_monster_mercenary` (`a_class`) VALUES (1);",
    "INSERT IGNORE INTO `t_monster_mercenary_ex` (`a_class`) VALUES (1);",
    # moonstone reward: nrecords==0 -> false; child Load(type) same table
    "INSERT IGNORE INTO `t_moonstone_reward` (`a_type`, `a_giftindex`, `a_giftcount`, `a_giftflag`, `a_giftprob`) VALUES (1, 1, 1, 0, 0);",
    # event automation: SELECT * FROM t_event, Open||MoveFirst -> false
    "INSERT IGNORE INTO `t_event` (`a_index`) VALUES (DEFAULT);",
    # raid data + trigger set + ox quiz (country=9 per OX_QUIZ_COUNTRY_CODE)
    "INSERT IGNORE INTO `t_raid_object_data` (`a_index`) VALUES (DEFAULT);",
    "INSERT IGNORE INTO `t_raid_data` (`a_index`) VALUES (DEFAULT);",
    "INSERT IGNORE INTO `t_raid_zone_data` (`a_index`) VALUES (DEFAULT);",
    "INSERT IGNORE INTO `t_trigger_set` (`a_index`) VALUES (DEFAULT);",
    "INSERT IGNORE INTO `t_oxquiz` (`a_country`) VALUES (9);",
]
for stmt in SEED_SQL:
    lines.append(stmt)

_sql = "\n".join(lines)

# Columns read via GetRec but absent from harvested DDL (SelectChar etc.) -> add to avoid GetRec crash
ADD_COLS = {'t_characters': ['a_attendance_assure', 'a_blood_point', 'a_flag', 'a_lcdatestamp', 'a_loseexp', 'a_losesp', 'a_newtuto_complete', 'a_pkcount', 'a_pkpenalty', 'a_pkpenaltyhp', 'a_pkpenaltymp', 'a_pkrecover', 'a_pluseffect_option', 'a_silence_pulse', 'a_subjob', 'a_title_index', 'a_was_yLayer', 'a_seal_skill_index', 'a_seal_skill_exp', 'a_quest_index', 'a_quest_value', 'a_quest_complete', 'a_quest_abandon'], 't_characters_guildpoint': ['a_active_skill_index', 'a_active_skill_level', 'a_etc_skill_index', 'a_etc_skill_level', 'a_passive_skill_index', 'a_passive_skill_level', 'a_seal_skill_exp', 'a_seal_skill_index'], 't_characters_factory': ['a_etc_event', 'a_quest_abandon', 'a_quest_complete', 'a_quest_index', 'a_quest_value', 'a_sskill'], 't_apets': ['a_accExp', 'a_accFaith', 'a_accStm', 'a_ai_enable', 'a_ai_slot', 'a_cooltime'], 't_pddata': ['a_chat_color', 'a_group_index', 'a_group_name'], 't_friend': ['a_block_idx_list', 'a_block_name_list', 'a_group_index', 'a_index'], 't_timer_item': ['a_effect', 'a_flag', 'a_item_idx', 'a_max_dur', 'a_now_dur', 'a_plus', 'a_proxy', 'a_serial', 'a_skill_index', 'a_use_time', 'a_used', 'a_used2', 'a_wear_pos']}
STR_COLSET = ['a_block_name_list', 'a_friend_name', 'a_group_name', 'a_pet_name', 'a_serial']
# extra t_characters list-columns read via dbChar (SelectChar lines377-449) -> VARCHAR
STR_TYPES = {'a_seal_skill_index': 512, 'a_seal_skill_exp': 512, 'a_quest_index': 1024, 'a_quest_value': 1024, 'a_quest_complete': 1024, 'a_quest_abandon': 1024}
import re as _re2
for _t, _cols in ADD_COLS.items():
    _pat = _re2.compile(r"(CREATE TABLE IF NOT EXISTS `" + _t + r"` \(.*?\n\) ENGINE)", _re2.S)
    _m = _pat.search(_sql)
    if not _m:
        raise SystemExit("ADD_COLS: table not found: " + _t)
    _defs = []
    for _c in _cols:
        if _c in STR_TYPES:
            _defs.append("  `" + _c + "` VARCHAR(%d) NOT NULL DEFAULT ''" % STR_TYPES[_c])
        elif _c in STR_COLSET:
            _defs.append("  `" + _c + "` VARCHAR(64) NOT NULL DEFAULT ''")
        else:
            _defs.append("  `" + _c + "` BIGINT NOT NULL DEFAULT 0")
    _block = _m.group(1)
    _newblock = _block.replace("\n) ENGINE", ",\n" + ",\n".join(_defs) + "\n) ENGINE", 1)
    _sql = _sql[:_m.start(1)] + _newblock + _sql[_m.end(1):]
print("ADD_COLS applied:", {k: len(v) for k, v in ADD_COLS.items()})

# t_characters: CreateChar INSERT omits a_enable -> default must be 1 (list queries filter a_enable=1)
import re as _re
_m = _re.search(r"(CREATE TABLE IF NOT EXISTS `t_characters` \(.*?)`a_enable` INT NOT NULL DEFAULT 0", _sql, _re.S)
if not _m:
    raise SystemExit("t_characters a_enable fix FAILED")
_sql = _sql[:_m.start(1)] + _m.group(1) + "`a_enable` INT NOT NULL DEFAULT 1" + _sql[_m.end(0):]
lines = _sql.split("\n")
print("t_characters a_enable default -> 1")

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")

print(f"files_scanned={files_scanned} tables={len(tables)} out={OUT} bytes={os.path.getsize(OUT)}")

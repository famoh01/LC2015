# LAST CHAOS FAMOH — Directive Report 2026-12-14 (read-path · format hardening · Thai push)

## STEP 0 — apply state resolved · **DONE**
- The two "stuck" applies were a phantom: 1,218 "missing" ids were rows with EMPTY `a_string` (nothing to translate). All 1,872 real expected values (clean engine + manual_b1 + login) were already landed and value-verified. `CHECK TABLE t_string` = **OK**.
- Quality instrument (translit-spy): A-set = 1,424 clean / 1,720 suspect strings (lowercase common words phoneticized) → **1,807 rows queued** to `translations/t_string_suspect_queue.json` (not lost — precise remainder).
- **Login 24 re-applied + verified byte-exact** (`apply_login24.sql`, sha256 `70f128ac…`): rows 2/3/6/9 restored from recorded TIS-620 hex; other 20 rebuilt with explicit codepoints (e.g. `เครื่องแม่ข่ายเต็ม กรุณาลองใหม่`, `เกินข้อจำกัดของ IP`) + logical-order checker. NOTE: hand-typed Thai this session flipped to visual order once — every manual apply now goes through `normalize()+checker+%s/%d/%%/\r\n audit` (see manual chunk 2 = 0 problems at apply).
- Hex spot-check 5 random rows = TIS-620 ✓ (e.g. `4169 BAE2C5E0…`). t_string: **7,196 rows total (R2 ✓), 3,858 filled** (1,872+200 verified-good + 1,786 suspect-flagged).

## STEP 1 — read-path proof · **DONE**
Full grep of 2015 server game-code (ShareLib/GameServer/Helper/LoginServer/SubHelper/Connector/Messenger/Include/Lib/Makefiles; `step1/grep_game.txt`):
- **(a)** the server SELECTs/sends NO t_string column — zero hits for `a_string_thai`, `a_string`, and zero locale switches (`G_THAI`/`USE_THAI`/`make usa` absent). Only reference: `GameServer/TrigerSet.h:50` comment `// t_string_index …` (client-side string id).
- **(b)** neither boot-cached nor per-request — **t_string never leaves the DB**.
- **(c)** `Local/th/StringUSA/strClient_th.lod` exists and is byte-identical to `Local/th/String/strClient_th.lod` (sha256 `e6e6b80c…`) — mirror already in sync ✓ (original tree ships only strClient in StringUSA).
- **Directive contingency triggered: the .lod sets ARE the localization surface** → all sets prioritized this turn (below).

## STEP 2 — format patch hardened · **DONE**
- **2.1** `UISelectServer.cpp:1145` (G_THAI branch): `strServerName.PrintF("\xca\xc7\xd2 %d", iServerNo);` = **option (iii)** — call passes ONLY subNum (real SubNumber 1/2/3), format consumes exactly one `%d` — no arg-mismatch possible. groupName/`strServer` unused in branch (safe).
- **2.2** literal is hex-escape `"\xca\xc7\xd2 %d"` + `// TIS-620: ห้อง` comment; no other literals touched.
- **2.3 harness PASS** (`famoh/harness/`): REAL 2015 `CTString::PrintF/VPrintF` bodies extracted verbatim from `Engine/Base/CTString.cpp`, compiled with g++ (allocator shims only), invoked exactly as the call site:
  `subNum=1 len=5 hex=cac7d22031` · `subNum=2 …cac7d22032` · `subNum=3 …cac7d22033` = **`ห้อง 1/2/3` TIS-620** ✓
- **2.4 runbook** = `famoh/patches/RUNBOOK_target_host.md` (10 lines).

## STEP 3 — Thai push · **DONE**
- **3.1 strSkill_th.lod** (layout cracked: 1,787 records × 3 fields): names engine-only → Thai (sha256 `b0ea809f…`, `.bak2` original, mirror saved); 2,835 desc strings → `skill_manual_queue.json`.
- **3.2 strQuest_th.lod** (811 records × 4 fields): names engine-only (sha256 `3dcc7bf2…`); 2,407 text entries appended to `t_string_remainder.json` per directive.
- **3.3 manual chunk 2 = 200 rows (b_index 220–419)** hand-translated in ONE file-based UPDATE (`apply_manual2.sql`, sha256 `aad2b0e3…`, mirrored): **verify PASS byte-exact, 200/200**, placeholders+%s/%d/%I64d/%%/CRLF-count audited (30 rows initially failed CRLF-structure audit → fixed before apply).
- **3.4 consistency audit: 13,730 English terms mapped across sets — 0 cross-set conflicts** (same term → same Thai everywhere). .lod-name lowercase-translit audit = **0 flagged**.
- **3.5 monsters CONFIRMED riding both surfaces**: `t_npc.a_index ↔ strNpcName_th id` 1:1 (id1 Werewolf→มนุษย์หมาป่า, id2 Elder Drake→มังกรอาวุโส, id20→พ่อค้าเกเรส identical bytes in DB `a_name_thai` and .lod). t_npc has `a_name_thai`/`a_descr_thai` columns: **1,306/1,453 names filled**, 147 empty + a_descr_thai 226 filled → remainder (engine names can fill; DB-only surface).

## STEP 4 — guards + live state · **DONE**
- ch1 GameServer restarted after the OOM kill: **clean boot** — connected SubHelper:50401 / Connector:4006 / Messenger:4112 / Helper:3000, zone regen active (`server/GameServer/ch1/LogFiles/Gameserver_1_1.log`).
- Real counts now: Helper 3000 ✓, Messenger 4112 ✓, SubHelper 50401 ✓, Connector 4006 ✓, LoginServer 4001 ✓, **ch1 up (0 players — real)**; ch2/ch3 down (2 GB box, sequential-only). Simultaneous 3-channel = target-host acceptance.

## Remainder (precise, nothing lost)
1. `t_string_suspect_queue.json` — 1,807 rows (engine-translit quality) to hand-rework.
2. `t_string_remainder.json` — 2,320 B-sentence uniques + appended 2,407 strQuest texts.
3. `skill_manual_queue.json` — 2,835 skill desc strings.
4. t_npc: 147 empty `a_name_thai` + `a_descr_thai` (226/1,453 filled).
5. Skill/quest NAMES are rough loanword translits (sanctioned engine-names) — optional glossary polish pass (e.g. `มากนูมพลัง` for Power Magnum).

## One-line status
STEP 0 DONE · STEP 1 DONE (server never sends t_string; .lod = localization surface) · STEP 2 DONE (`ห้อง 1/2/3` proven with real 2015 PrintF) · STEP 3 DONE (200-row manual chunk + skill/quest .lod + audits) · STEP 4 DONE (ch1 up, real counts).

# LC_FAMOH 2015-EP4 — Directive Report 2026-12-14 (live-count fix + Thai surface redirect)

**Scope (R1):** june-2015 EP4 tree only. **DB:** ep4_data/ep4_db/ep4_db_auth/ep4_post (mariadb 3306). **Order convention (NEW, evidence-locked):** .lod Thai = VISUAL order (see §7). All ids/order/counts preserved in place (R2).

---

## 1. STEP 0.1 — binary read-path scan → VERDICT LOCKED
Chunked scanner `famoh/step1/bin_scan.py` over **every** binary (`famoh/server/`: Connector 77/72, LoginServer, Helper, SubHelper, Messenger, GameServer_d 121, GameServer):
- `t_string` hits = 72–121 per binary, **100% boost RTTI/error substrings** (`bad_format_string`, `format-string`, `as_short_string`, `too_few_args`) — zero SQL/query context.
- `a_string_thai`, `a_string`, `t_string_index`, `20 61 5F 73` (" a_s") = **0 hits everywhere**.

**⇒ `.lod` files are THE visible Thai surface. t_string row-filling is deferred to cleanup-last** (landing already verified rows remain valid; no further t_string pushes). Evidence: `famoh/step1/bin_scan.txt` (SCAN_DONE).

## 2. STEP 0.2 — HIT-FIX: format name + REAL live count (channel select)
`Engine/Interface/UISelectServer.cpp` line 1146 (byte ~35555), count logic lines 613/746/1169–1183.
- **BEFORE** `strServerName.PrintF("\xca\xc7\xd2 %d", iServerNo);` → **AFTER** `strServerName.PrintF("\xca\xc7\xd2 %d (%d)", iServerNo, (sInfo.iPlayerNum < 0) ? 0 : sInfo.iPlayerNum);` (+ documenting comment line 1145).
- sha256 `6c0efba937e4f5e08acc12c07da89f25aacfc7dff83e38fa1a8b49cb77f7747c` → `7f7a362b51761b0a89bb9087866414ddb32cea62c257f3ed1f6d041a943549bf`.
- Live source: `sInfo.iPlayerNum` ← `MSG_LOGINSERV_PLAYER` (PlayerNumMsg → Connector MSG_CONN_PLAYER_PEP → AddToServerList), stored line 746. Negative→0.
- The dropped 3rd arg was the PvP tag (`_S(2417)`/`_S(5599)` G_THAI / "(PvP)" G_USA) — never a count; buckets `_S(371–374)` still render in their own field (lines 1169–1183).
- **Harness re-run PASS** (`famoh/harness/printf_out.txt`): `cac7d2203120283029` / `cac7d2203220283029` / `cac7d2203320283029` = `ห้อง 1/2/3 (0)`; live bindings `ห้อง 1 (7)`=`cac7d2203120283729`, `ห้อง 2 (123)`, `ห้อง 3 (4567)`.
- **Runbook §3** now carries final bytes, sha256, BOTH paths (rebuild via LCClient.sln = required for counts; binary string patch = same-length label fixes only — a string patch cannot add the 2nd argument).

## 3. STEP 1.1 — load-path lock + mirrors
Readme quote (`audit/LC2015/Client/Readme.Strings.lod.txt`, 288 B): **`Local\<locale>\String\strClient_<locale>.lod`** (e.g. `Local\us\String\strClient_us.lod`; also lists new ids 9284–9286 Borderless/Aspect Ratio/Graphics API). All 6 translated sets mirrored byte-identical into `Local/th/StringUSA/` + `famoh/mirrors/` — pairs recorded in `famoh/step1/mirror_sha256_pairs.txt` (strClient `eb35aba3…` current batch-1 state, strItem `7451f454…`, strNpcName `c03a9cba…`, strNPCShop `2a23a922…`, strSkill `b0ea809f…`, strQuest `3dcc7bf2…`).

## 4. STEP 1.2 — FONT CHECK → TARGET-HOST BLOCKER
`find` over `audit/LC2015` + `famoh/client` + `famoh/resources`: `*.ttf/*.ttc/*.otf/*font*` = **0 files**. Thai glyphs will render tofu until the target host installs a Thai-capable font. Runbook §1 states it.

## 5. STEP 1.3 — inventory + coverage matrix (= work list)
`famoh/step1/coverage_matrix.txt` (every .lod in `Local/th/String` + `StringUSA`):

| set | recs | English remaining | empty | notes |
|---|---|---|---|---|
| strClient (nf=1, ids 1–9283 sparse) | 7,207 | **5,956** | 1,215 | +30 Thai (done) + 6 punctuation-only; directive "~7,178" superseded by exact parse |
| strSkill (nf=3) | 1,787 | 2,830 (descs) | 808 | names Thai |
| strQuest (nf=4) | 811 | 2,407 (texts) | 32 | names Thai |
| strItemCollection | 404 | 806 | — | |
| strNPCHelp | 274 | 415 | 133 | |
| strAction | 56 | 110 | | |
| strHelp | 56 | 106 | | |
| strSSkill | 26 | 52 | | |
| strAffinity/strCombo/strLacarette/strOption/strRareOption/strSetItem (nf=1) | 13/198/3/113/134/182 | recount-pending | | |
| strItem / strNpcName / strNPCShop | 9,969 / 1,436 / 68 | **0** | | 100% Thai ✓ |
| StringUSA | 6 sets | — | | byte-identical mirrors |

## 6. STEP 2.A — strClient_th batch 1 (labels + template-bank) — DONE
Counts: 7,207 records → labels 2,746 / sentences 3,210 / empty 1,215 / Thai 30 / other 6.
- **Method (per R4):** short labels = curated UI lexicon (78 terms, glossary-consistent: Attack=โจมตี, Trade=แลกเปลี่ยน, Server=เครื่องแม่ข่าย, Channel=ห้อง, …) + engine NOUNS hits; **any translit fallback = suspect-quarantine** (detector + placeholder/bracket audits).
- **Template bank:** 3,099 unique templates clustered (placeholders %s/%d/%I64d/%% + digits slotted, CRLF preserved); **44 top templates hand-translated ONCE** → **133 rows written** slot-filled (0 audit fails; 0 unmatched keys).
- **Written: 386 rows** (253 labels + 133 template rows). **Quarantined (suspect): 2,493 labels.** **Remainder: 5,570 ids** (exact list `famoh/translations/strClient_remainder_ids.txt`; quarantine `strClient_label_quarantine.json`; templates `strClient_templates.json`).
- sha256 `eb35aba35675c5bbf3d0746236d87c9217eb7da594a427963fc153d6c3514222`, mirrored to `famoh/mirrors/strClient_th.lod.mirror` + `Local/th/StringUSA/strClient_th.lod`; ids/order/counts verified in place (7,207 ids, end-exact).
- 10 sample prints (visual-order bytes): `Titan→ไททัน`, `Knight→อัศวิน`, `Healer→นักบวช`, `Mage→นักเวท`, `Sorcerer→พ่อมด`, `Magic Attack→การโจมตีเวทมนตร์`, `Trade→แลกเปลี่ยน`, `You do not have enough gold.→เจ้ามีทองไม่เพียงพอ`, `Please select a character.→กรุณาเลือกตัวละคร`, `Your inventory is full.→ช่องเก็บของของเจ้าเต็ม`. Full log `famoh/step1/batch1_log.txt`.
- Engine fix on record: `translit()` kept at visual-order emission (เ/โ insert-before-consonant) to match ground truth; `thai_engine.py` unchanged from its shipped behavior.

## 7. ORDER CONVENTION — ground truth discovered (affects all .lod work)
Original `t_npc` dump rows carry real Thai (e.g. `'หมาป่าเลสเซอร์'`, id 1) with cps `0xE40,0xE25,…` = **เ before ล = VISUAL order**. The client's data surface is visual-order; all .lod content (batch 1 included) is written in visual order. **t_string rows** (login-24 + manual chunks) were normalized to logical order — harmless (DB-only, never sent per §1) but flagged for cleanup-last together with the rest of t_string.

## 8. STEP 3.1 — t_npc copy — DONE
507 records with descriptions copied from strNpcName_th (UNHEX CASE): +132 names +455 descs → `a_name_thai` **1,438/1,453** (15 empty), `a_descr_thai` **681**. 1:1 byte-verified vs .lod (spotted ids 1/2/23). Remainder 18 ids absent from the .lod: `147, 259, 336, 341, 342, 425, 426, 427, 428, 455, 481, 493, 511, 514, 515, 516, 518, 843`.

## 9. STEP 3.2 — runbook hardened
`famoh/patches/RUNBOOK_target_host.md`: sha256 before/after discipline, exact file+offset+bytes of the format patch, BOTH paths (LCClient.sln rebuild = counts; binary string patch = same-length labels only), SubNumber 1/2/3→4101/4113/4114, real counts (0 when down), log4cxx FileAppender, no billing stub, glibc only, font install step, acceptance checklist (`คริส`, `ห้อง 1/2/3` + LIVE counts matching MSG_LOGINSERV_PLAYER, Thai glyph check, item/NPC/skill/quest spot-checks).

## 10. STEP 4 guards — standing
glibc only; log4cxx FileAppender; no billing stub; SubNumber→4101/4113/4114; counts always real (0 when down).

## 11. Next batches (work list)
1. **2.A cont.:** strClient sentence residual (5,570 ids: template bank mid-tail + manual residual + 2,493 quarantined labels needing curated lexicon).
2. **2.B:** strSkill descs (2,830) + strQuest texts (2,407) — template-bank + manual residual (skill names/tool-tips glossary consistent with `กาวินฟ้าร้อง` etc.).
3. **2.C:** strItemCollection 806 / strNPCHelp 415 / strAction 110 / strHelp 106 / strSSkill 52 + nf=1 sets — names/labels first, CRLF audit (30-row lesson).
4. **cleanup-last (t_string):** 1,807 suspect rows rework, row 118 junk clear, filler_flag reconciliation (~218 stale flags), optional logical→visual order flip.

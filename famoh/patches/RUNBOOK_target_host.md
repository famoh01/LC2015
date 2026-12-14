# RUNBOOK — target host (LC2015 EP4) — hardened 2026-12-14

## 0. Safety
- glibc only (no jemalloc). `LD_LIBRARY_PATH=/home/user/famoh/libs/lib`.
- log4cxx must use FileAppender (not ConsoleAppender). No billing stub — leave billing untouched.
- SubNumber mapping: ch1=4101, ch2=4113, ch3=4114 (Connector `EX_PORT_1..3`, `MaxSubServer=3`).
- Player counts must ALWAYS be real (MSG_LOGINSERV_PLAYER). When a channel is down, render 0 — never synthesize.
- Every critical write (patched binary / filled .lod / filled SQL) → immediate sha256 + mirrored copy (FUSE is flaky).
- .lod codepoint convention = **VISUAL order** (preposed vowels เ/แ/โ/ใ/ไ stored before their consonant) — matches original game data (evidence: t_npc dump `'หมาป่าเลสเซอร์'` = cps 0xE40,0xE25,…). Do NOT normalize to logical order.

## 1. Fonts (BLOCKER — from STEP 1.2)
The tree ships **zero font files** (`*.ttf/*.ttc/*.otf` = 0 hits, famoh + audit trees). Install a Thai-capable font on the host (e.g. Angsana New / Cordia New / Sarabun / Noto Sans Thai) BEFORE first client run, else all Thai renders tofu.

## 2. Data files (client)
Load convention (Readme.Strings.lod.txt, verbatim): `Local\<locale>\String\strClient_<locale>.lod`
- Client locale = `th` → loaded folder is `Local\th\String\`. StringUSA mirrors are belt-and-braces (byte-identical copies).
- 6 translated sets (sha256, 2026-12-14): strClient `eb35aba3…` (batch-1 state) / strItem `7451f454…` / strNpcName `c03a9cba…` / strNPCShop `2a23a922…` / strSkill `b0ea809f…` / strQuest `3dcc7bf2…`.
- Keep record ids / order / counts in place. Never re-sort.

## 3. The live-count format patch (STEP 0.2 — FINAL bytes)
File: `Engine/Interface/UISelectServer.cpp` (LC2015 client tree).
- sha256 before `6c0efba937e4f5e08acc12c07da89f25aacfc7dff83e38fa1a8b49cb77f7747c` → after `7f7a362b51761b0a89bb9087866414ddb32cea62c257f3ed1f6d041a943549bf`.
- Offset ≈ byte 35555 (line 1146). Line 1145 comment documents the change.
- BEFORE (source bytes): `strServerName.PrintF("\xca\xc7\xd2 %d", iServerNo);`   // "ห้อง %d"
- AFTER  (source bytes): `strServerName.PrintF("\xca\xc7\xd2 %d (%d)", iServerNo, (sInfo.iPlayerNum < 0) ? 0 : sInfo.iPlayerNum);`   // "ห้อง %d (%d)"
- Compiled string literal bytes: BEFORE `CA C7 D2 20 25 64 00` ("ห้อง %d") → AFTER `CA C7 D2 20 25 64 20 28 25 64 29 00` ("ห้อง %d (%d)").
- Count source: `sInfo.iPlayerNum` ← Connector `MSG_LOGINSERV_PLAYER` (PlayerNumMsg); store point `ServerInfo.iPlayerNum = lPlayerNum`. Negative → 0.
- Bucket strings still render in their own field: -1→_S(372), ≥cci_iFullUsers→_S(373), ≥cci_iBusyUsers→_S(374), else _S(371) — do not merge buckets into the name.

### Path A — rebuild (RECOMMENDED, required for the count display)
1. Open `LCClient.sln` (VS2019/DX9 tree) → apply the source edit above if not already in tree → Rebuild → `LCClient.exe`.
2. sha256 the new exe + copy to `famoh/mirrors/` before deploying.
3. Acceptance checklist (below) must pass.

### Path B — binary string patch of the built client (labels only!)
- The compiled literal can be found in the exe with pattern `CA C7 D2 20 25 64 00`. Same-length byte fixes to compiled-in Thai literals are safe in-place (sha256 before/after + mirror).
- The COUNT display CANNOT be added by a string patch: the AFTER literal is 5 bytes longer AND needs a second pushed argument (`iPlayerNum`) at the call site. A string patch alone would leave `%d` reading garbage — do NOT attempt. If rebuild is impossible on the host, ship with `ห้อง %d` (no count) rather than a garbage count.

## 4. Deploy order
1. DB up (mariadb 3306, root/`lastchaos123`, socket `famoh/run/mariadb.sock`).
2. Start order: Helper → Messenger → SubHelper → Connector → LoginServer → GameServer (per channel 4101/4113/4114, sequential on small boxes).
3. Deploy .lod sets to `Local\th\String\` (+ StringUSA mirrors).
4. Deploy patched `LCClient.exe` (Path A) to each client machine.

## 5. Acceptance checklist (must ALL pass)
- [ ] Login screen: 3 channels show `ห้อง 1` / `ห้อง 2` / `ห้อง 3` (player-facing `คริส`, never KRIS).
- [ ] Each channel shows its LIVE count in parentheses, e.g. `ห้อง 1 (0)` when down / `ห้อง 2 (123)` when up — counts match MSG_LOGINSERV_PLAYER, never random.
- [ ] Thai glyphs render everywhere (no tofu) — fonts installed per §1.
- [ ] Spot-check item names (e.g. `ดาบมังกรเงิน`), NPC names (e.g. `มนุษย์หมาป่า`), skill names (`กาวินฟ้าร้อง`), quest names (`โจรแห่งกองอัศวิน`) show correct Thai in-game.
- [ ] Channel status buckets (ปกติ/หนาแน่น/เต็ม/ออฟไลน์) render in their own field.
- [ ] No crash on server list open; channel select enters game.

#!/usr/bin/env python3
"""Round-3: locate where the Reborn client stores its server address + decode launch args."""
import os
import re
import struct
import sys
import zipfile

ZIP_PATH, OUT_DIR, REPORT_PATH = sys.argv[1:4]
os.makedirs(OUT_DIR, exist_ok=True)
out = ["# Server-address hunt (round 3)\n"]

PORTS = [3000, 4001, 4006, 4101, 4112, 4113, 4114, 50401]
NAME_RE = re.compile(r"(lccnct|stobm|server|conn|addr|host|ipaddr|\.dta$|\.bin$)", re.I)
STR_RE = re.compile(rb"[\x20-\x7e]{5,110}")
NEEDLE_STR = [b"4001", b"4101", b"4113", b"4006", b"lccnct", b"stobm", b"ServerIP",
              b"server_addr", b"connect", b"gameArguments", b"fkzk", b"usage", b"Usage"]
SWITCH_RE = re.compile(rb"\-[a-zA-Z]{4,14}\b")

with zipfile.ZipFile(ZIP_PATH) as zf:
    names = zf.namelist()

    # 1) config-like members
    cands = [n for n in names if NAME_RE.search(n) and not n.endswith("/")
             and zf.getinfo(n).file_size < 5 * 1024 * 1024]
    out.append(f"## config-like members ({len(cands)})")
    for n in cands[:40]:
        out.append(f"- {n} ({zf.getinfo(n).file_size} B)")
    # extract small textish ones
    for n in cands:
        if zf.getinfo(n).file_size > 512 * 1024:
            continue
        base = os.path.basename(n)
        if not base:
            continue
        dest = os.path.join(OUT_DIR, "cfg_" + base)
        try:
            open(dest, "wb").write(zf.read(n))
        except Exception:
            continue
        data = open(dest, "rb").read()
        # dump if mostly text
        printable = sum(32 <= c < 127 or c in (9, 10, 13) for c in data) / max(1, len(data))
        if printable > 0.75:
            try:
                txt = data.decode("utf-8")
            except UnicodeDecodeError:
                txt = data.decode("latin-1", "replace")
            out.append(f"\n### TEXT {n}\n```\n{txt[:3500]}\n```")
        else:
            strs = [m.group(0).decode("latin-1") for m in STR_RE.finditer(data)][:40]
            out.append(f"\n### BIN {n} strings: {strs[:25]}")

    # 2) full server_select.xml (look for count/%d)
    for n in names:
        if n.endswith("server_select.xml"):
            xml = zf.read(n).decode("utf-8", "replace")
            out.append("\n## server_select.xml (full)\n```\n" + xml[:9500] + "\n```")
            pats = re.findall(r"%d|player|count|num|จำนวน", xml, re.I)
            out.append(f"- count-ish patterns in xml: {pats[:20]}")

    # 3) binaries: port probes + needles
    for want in ("Bin/Nksp.exe", "Bin/Engine.dll", "Bin/GameMP.dll", "RebornLauncher.exe"):
        hits = [n for n in names if n.endswith("/" + want)]
        if not hits:
            out.append(f"\n## {want}: MISSING")
            continue
        data = zf.read(hits[0])
        out.append(f"\n## {want} ({len(data)} B)")
        # ports as binary LE u16 and u32
        found_ports = []
        for p in PORTS:
            u16 = struct.pack("<H", p)
            u32 = struct.pack("<I", p)
            c16, c32 = data.count(u16), data.count(u32)
            if c16 or c32:
                found_ports.append(f"{p}(u16x{c16},u32x{c32})")
        out.append(f"- port constants (binary): {', '.join(found_ports) or 'none'}")
        # needle strings
        for nd in NEEDLE_STR:
            idx = 0
            shown = 0
            while shown < 4:
                i = data.lower().find(nd.lower(), idx)
                if i < 0:
                    break
                ctx = data[max(0, i - 45): i + 70]
                ctxs = "".join(chr(c) if 32 <= c < 127 else "." for c in ctx)
                out.append(f"- `{nd.decode()}` @{i}: …{ctxs}…")
                idx = i + 1
                shown += 1
        # switch-style args sample
        sw = sorted({m.group(0).decode() for m in SWITCH_RE.finditer(data)})[:30]
        out.append(f"- arg-like switches: {', '.join(sw) or '-'}")

text = "\n".join(out) + "\n"
open(REPORT_PATH, "w", encoding="utf-8").write(text)
print(text[:7000])

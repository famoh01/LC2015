#!/usr/bin/env python3
"""Round-2: fingerprint the client's protocol/version/port family vs our june-2015 server."""
import os
import re
import struct
import sys
import zipfile

ZIP_PATH, OUT_DIR, REPORT_PATH, OUR_SRC = sys.argv[1:5]
os.makedirs(OUT_DIR, exist_ok=True)

TARGETS = [
    "Bin/Nksp.exe", "Bin/Engine.dll", "Bin/GameMP.dll", "Bin/EntitiesMP.dll",
    "Data/Etc/Setting.ini", "Data/Interface/xml/server_select.xml",
    "launcher.config.json", "Data/Map.dta",
]
VER_RE = re.compile(rb"\b\d{4,5}\.\d{1,3}\b|\b1\.50\b")
PORT_RE = re.compile(rb"\b(?:3000|4001|4006|4101|4102|4112|4113|4114|50401|8888)\b")
KEY_RE = re.compile(rb"LoginServer|Connector|GameServer|SubHelper|Messenger|Helper|billing|gamigo|hamachi|reborn", re.I)
URL_RE = re.compile(rb"https?://[\x20-\x7e]{5,90}")
STR_RE = re.compile(rb"[\x20-\x7e]{6,}")

out = ["# Client fingerprint (round 2)\n"]

# ---- extract targets ----
with zipfile.ZipFile(ZIP_PATH) as zf:
    names = zf.namelist()
    for t in TARGETS:
        hits = [n for n in names if n.endswith("/" + t) or n == t]
        if not hits:
            out.append(f"- MISSING `{t}`")
            continue
        data = zf.read(hits[0])
        dest = os.path.join(OUT_DIR, os.path.basename(t))
        open(dest, "wb").write(data)
        out.append(f"- extracted `{hits[0]}` ({len(data)} B)")

# ---- text files: full content ----
for fn in ("Setting.ini", "server_select.xml", "launcher.config.json", "Map.dta"):
    p = os.path.join(OUT_DIR, fn)
    if not os.path.exists(p):
        continue
    raw = open(p, "rb").read()
    try:
        txt = raw.decode("utf-8")
    except UnicodeDecodeError:
        txt = raw.decode("latin-1", "replace")
    out.append(f"\n## {fn} (full, capped 6KB)\n```\n{txt[:6000]}\n```")

# ---- binaries: version/port/keyword strings ----
for fn in ("Nksp.exe", "Engine.dll", "GameMP.dll", "EntitiesMP.dll"):
    p = os.path.join(OUT_DIR, fn)
    if not os.path.exists(p):
        continue
    data = open(p, "rb").read()
    vers = sorted({m.group(0).decode() for m in VER_RE.finditer(data)})
    ports = sorted({m.group(0).decode() for m in PORT_RE.finditer(data)})
    keys = sorted({m.group(0).decode() for m in KEY_RE.finditer(data)})[:20]
    urls = sorted({m.group(0).decode() for m in URL_RE.finditer(data) if b"microsoft" not in m.group(0).lower() and b"w3.org" not in m.group(0).lower()})[:15]
    out.append(f"\n## {fn}")
    out.append(f"- version-like tokens ({len(vers)}): {', '.join(vers[:40]) or '-'}")
    out.append(f"- ports seen: {', '.join(ports) or '-'}")
    out.append(f"- keywords: {', '.join(keys) or '-'}")
    out.append(f"- urls: {', '.join(urls) or '-'}")

# ---- our server side facts ----
out.append("\n## Our june-2015 server side")
lcver = []
for root, dirs, files in os.walk(OUR_SRC):
    dirs[:] = [d for d in dirs if d not in (".git",)]
    for f in files:
        if f in ("Makefile", "makefile.inc") or f.endswith(".inc"):
            try:
                for line in open(os.path.join(root, f), encoding="latin-1"):
                    if re.search(r"^LC_VER\s*=|LC_VER\s*=\s*[^\\]", line) and "OPT_VER" not in line:
                        lcver.append(line.strip()[:100])
            except OSError:
                pass
out.append(f"- LC_VER assignments: {lcver[:6] or 'not found'}")
# version enforcement in LoginServer/GameServer?
hits = []
for sub in ("LoginServer", "GameServer", "ShareLib"):
    d = os.path.join(OUR_SRC, sub)
    for root, dirs, files in os.walk(d):
        for f in files:
            if f.endswith((".cpp", ".h")):
                p = os.path.join(root, f)
                try:
                    data = open(p, "rb").read()
                except OSError:
                    continue
                for m in re.finditer(rb".{0,60}(?:15000|CurrentVersion|VERSION_CHECK|CheckVersion|version check).{0,60}", data, re.I):
                    hits.append(f"{sub}/{f}: " + m.group(0).decode("latin-1", "replace")[:130])
                    if len(hits) >= 12:
                        break
        if len(hits) >= 12:
            break
    if len(hits) >= 12:
        break
out.append("\n## version-related lines in OUR server source")
for h in hits:
    out.append(f"- {h}")
if not hits:
    out.append("- (no explicit client-version enforcement found in LoginServer/GameServer/ShareLib)")

text = "\n".join(out) + "\n"
open(REPORT_PATH, "w", encoding="utf-8").write(text)
print(text[:7000])

#!/usr/bin/env python3
"""Inspect a downloaded LC client zip: structure, IP lock, version, strClient lod compat."""
import io
import os
import re
import struct
import sys
import zipfile

ZIP_PATH = sys.argv[1]
OUT_DIR = sys.argv[2]
REPORT_PATH = sys.argv[3]
OUR_LOD = sys.argv[4] if len(sys.argv) > 4 else ""

os.makedirs(OUT_DIR, exist_ok=True)
report = []
ips_found = {}      # ip -> set(files)
version_hits = {}   # text -> set(files)
url_hits = {}
extracted = []
lod_info = {}

SEL_EXT = (".ini", ".cfg", ".dta", ".txt", ".dll", ".exe", ".bat", ".dat")
SEL_KEY = ("newstobm", "readme", "server", "config", "lccnct", "strclient")


def add(mapping, key, src):
    mapping.setdefault(key, set()).add(os.path.basename(src))


def strings_from_bytes(data, minlen=5):
    return re.findall(rb"[\x20-\x7e]{%d,}" % minlen, data)


IP_RE = re.compile(rb"\b(?:\d{1,3}\.){3}\d{1,3}\b")
VER_RE = re.compile(rb"\b15000\.\d+|\b1\.50\b|\bCurrentVersion\b|\bVERSION\b", re.I)
URL_RE = re.compile(rb"https?://[\x20-\x7e]{4,80}|www\.[\x20-\x7e]{4,60}", re.I)

BAD_IP = {b"0.0.0.0", b"127.0.0.1", b"255.255.255.255"}


def parse_str_lod(path, label):
    """header 2x u32, then recs [id u32][len u32][text]*nf (nf=1 for strClient)."""
    out = {"label": label, "ok": False}
    try:
        data = open(path, "rb").read()
        if len(data) < 8:
            out["err"] = "too small"
            return out
        n1, n2 = struct.unpack_from("<II", data, 0)
        pos = 8
        ids = []
        recs = 0
        thai_bytes = 0
        while pos + 8 <= len(data):
            rid, rlen = struct.unpack_from("<II", data, pos)
            pos += 8
            if rlen > len(data) - pos:
                out["err"] = f"len overflow at rec {recs} id={rid}"
                break
            txt = data[pos:pos + rlen]
            pos += rlen
            recs += 1
            ids.append(rid)
            if any(0xA1 <= b <= 0xFB for b in txt[:20]):
                thai_bytes += 1
        out.update(ok=(pos == len(data)), n1=n1, n2=n2, recs=recs,
                   first_ids=ids[:8], last_ids=ids[-5:],
                   thai_recs=thai_bytes, size=len(data))
        out["ids"] = ids
    except Exception as e:  # noqa
        out["err"] = repr(e)
    return out


with zipfile.ZipFile(ZIP_PATH) as zf:
    members = zf.infolist()
    report.append(f"# Client inspect report\n")
    report.append(f"- zip: `{os.path.basename(ZIP_PATH)}` ({os.path.getsize(ZIP_PATH)} bytes)")
    report.append(f"- members: {len(members)}")
    top = {}
    for m in members:
        top[m.filename.split("/")[0]] = top.get(m.filename.split("/")[0], 0) + 1
    report.append("- top entries: " + ", ".join(f"`{k}`({v})" for k, v in list(top.items())[:12]))

    selected = []
    for m in members:
        if m.is_dir() or m.file_size > 300 * 1024 * 1024:
            continue
        low = m.filename.lower()
        base = os.path.basename(low)
        if base.endswith(SEL_EXT) or any(k in low for k in SEL_KEY):
            selected.append(m)
    report.append(f"- selected for extraction: {len(selected)}")

    lod_paths = []
    for m in selected:
        base = os.path.basename(m.filename)
        if not base:
            continue
        dest = os.path.join(OUT_DIR, base)
        try:
            with zf.open(m) as src, open(dest, "wb") as dst:
                dst.write(src.read())
            extracted.append((m.filename, m.file_size))
            if re.search(r"strclient.*\.lod$", base.lower()):
                lod_paths.append(dest)
        except Exception as e:  # noqa
            report.append(f"- extract FAIL `{m.filename}`: {e!r}")

    # scan extracted files
    for fn in os.listdir(OUT_DIR):
        p = os.path.join(OUT_DIR, fn)
        try:
            data = open(p, "rb").read()
        except OSError:
            continue
        for s in strings_from_bytes(data):
            for ip in IP_RE.findall(s):
                if ip not in BAD_IP and all(0 <= int(x) <= 255 for x in ip.split(b".")):
                    add(ips_found, ip, fn)
            if VER_RE.search(s):
                add(version_hits, s.decode("latin-1")[:70], fn)
            um = URL_RE.search(s)
            if um and b"microsoft" not in s.lower() and b"w3.org" not in s.lower():
                add(url_hits, um.group(0).decode("latin-1")[:70], fn)

    # locale th presence
    th_members = [m.filename for m in members if "/th/" in m.filename.lower() or m.filename.lower().startswith("th/")]
    report.append(f"- members under locale `th`: {len(th_members)}" + (" e.g. " + ", ".join(f"`{x}`" for x in th_members[:3]) if th_members else ""))

    # lod compare
    our_ids = []
    if OUR_LOD and os.path.exists(OUR_LOD):
        our = parse_str_lod(OUR_LOD, "ours")
        our_ids = our.get("ids", [])
        report.append(f"- OUR strClient: recs={our.get('recs')} ok={our.get('ok')}")

    for lp in lod_paths:
        info = parse_str_lod(lp, os.path.basename(lp))
        ids = info.pop("ids", [])
        lod_info[os.path.basename(lp)] = info
        line = (f"- THEIR `{os.path.basename(lp)}`: recs={info.get('recs')} ok={info.get('ok')} "
                f"n1={info.get('n1')} n2={info.get('n2')} thai_recs={info.get('thai_recs')} err={info.get('err')}")
        report.append(line)
        if our_ids and ids:
            same = ids == our_ids
            overlap = len(set(ids) & set(our_ids))
            report.append(f"  - id sequence identical to ours: **{same}** (overlap {overlap}/{len(our_ids)})")

# ---- verdicts ----
report.append("\n## IP findings")
for ip, files in sorted(ips_found.items()):
    report.append(f"- `{ip.decode()}` in {', '.join(sorted(files)[:4])}")

report.append("\n## Version-ish findings")
for t, files in list(version_hits.items())[:15]:
    report.append(f"- `{t}` ({', '.join(sorted(files)[:3])})")

report.append("\n## URL findings")
for t, files in list(url_hits.items())[:10]:
    report.append(f"- `{t}` ({', '.join(sorted(files)[:3])})")

report.append("\n## Extracted files")
for name, size in extracted[:60]:
    report.append(f"- {name} ({size} B)")

text = "\n".join(report) + "\n"
with open(REPORT_PATH, "w", encoding="utf-8") as f:
    f.write(text)
print(text[:7000])

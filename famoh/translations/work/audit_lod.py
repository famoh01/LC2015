#!/usr/bin/env python3
"""Audit translation JSONs against a template sheet (generic).
Usage: python3 audit_lod.py <sheet_base> <trans_prefix>
  e.g. python3 audit_lod.py work/sskill_sheet work/sskill_trans
Sheet lines: idx<TAB>escaped-template. Trans files: <prefix>_*.json {idx: thai}
Same rules as audit_sents.py: toks order, breaks, digits, brackets/parens,
no-thai, identity-english, glossary, tis-620 encode.
"""
import json, re, sys, glob, os

def load_sheet(path):
    src = {}
    with open(path) as f:
        for line in f:
            i, _, t = line.rstrip('\n').partition('\t')
            out = []
            j = 0
            while j < len(t):
                if t[j] == '\\' and j + 1 < len(t):
                    n = t[j+1]
                    if n == '\\': out.append('\\'); j += 2; continue
                    if n == 'r': out.append('\r'); j += 2; continue
                    if n == 'n': out.append('\n'); j += 2; continue
                    if n == 't': out.append('\t'); j += 2; continue
                out.append(t[j]); j += 1
            src[int(i)] = ''.join(out)
    return src

def brks(s): return re.findall(r'\r\n|\n\r|\r|\n', s)
TOK = r'\{S\}|\{D\}|\{IQ\}|\{P\}|\{N\}'
def toks(s): return re.findall(TOK, s)
def digits(s): return re.findall(r'\d+', s)

def main():
    if len(sys.argv) < 3:
        print(__doc__); return 2
    sheet, prefix = sys.argv[1], sys.argv[2]
    src = load_sheet(sheet)
    files = sorted(glob.glob(prefix + '_*.json'))
    if not files:
        print('no trans files for', prefix); return 2
    trans = {}
    for fp in files:
        d = json.load(open(fp))
        dup = set(d) & set(trans)
        if dup: print(f'DUP keys across {fp}: {sorted(dup)[:5]}')
        trans.update(d)
    fails = []
    for k, v in trans.items():
        i = int(k)
        if i not in src:
            fails.append((k, 'unknown idx')); continue
        s = src[i]
        if v == s:
            if re.search(r'[A-Za-z]{3,}', s):
                fails.append((k, f'identity-english :: {s[:60]!r}'))
            continue
        if toks(s) != toks(v):
            fails.append((k, f'toks src={toks(s)} th={toks(v)} :: {s[:60]!r} -> {v[:60]!r}'))
        if brks(s) != brks(v):
            fails.append((k, f'breaks src={brks(s)} th={brks(v)} :: {s[:60]!r} -> {v[:60]!r}'))
        if digits(s) != digits(v):
            fails.append((k, f'digits src={digits(s)} th={digits(v)} :: {s[:60]!r} -> {v[:60]!r}'))
        if s.count('[') != v.count('[') or s.count(']') != v.count(']'):
            fails.append((k, f'brackets :: {s[:60]!r} -> {v[:60]!r}'))
        if s.count('(') != v.count('(') or s.count(')') != v.count(')'):
            fails.append((k, f'parens :: {s[:60]!r} -> {v[:60]!r}'))
        if re.search(r'[A-Za-z]{3,}', s) and not re.search(r'[฀-๿]', v) \
                and not re.fullmatch(r'[\d\s%().+\-/:,\[\]<>a-zA-Z{}]*', v):
            fails.append((k, f'no-thai :: {s[:60]!r} -> {v[:60]!r}'))
        for bad in ('KRIS', 'Kris', 'Attack', 'Trade', 'Server', 'Channel', 'Inventory'):
            if bad in v:
                fails.append((k, f'glossary:{bad} :: {v[:60]!r}'))
        try:
            v.encode('tis-620')
        except Exception as e:
            fails.append((k, f'encode:{e}'))
    print(f'entries={len(trans)} fails={len(fails)}')
    for k, m in fails[:40]:
        print(' FAIL', k, m)
    return 1 if fails else 0

if __name__ == '__main__':
    sys.exit(main())

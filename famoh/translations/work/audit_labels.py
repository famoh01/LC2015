#!/usr/bin/env python3
"""Audit label translation JSONs against source sheet."""
import json, re, sys, glob, os

def load_sheet(path):
    src = {}
    with open(path) as f:
        for line in f:
            i, _, t = line.rstrip('\n').partition('\t')
            # unescape \\ \r \n \t
            out = []
            j = 0
            while j < len(t):
                if t[j] == '\\' and j+1 < len(t):
                    n = t[j+1]
                    if n == '\\': out.append('\\'); j += 2; continue
                    if n == 'r': out.append('\r'); j += 2; continue
                    if n == 'n': out.append('\n'); j += 2; continue
                    if n == 't': out.append('\t'); j += 2; continue
                out.append(t[j]); j += 1
            src[int(i)] = ''.join(out)
    return src

def brks(s): return re.findall(r'\r\n|\n\r|\r|\n', s)
def phs(s): return re.findall(r'%%|%[+\-]?(?:\d+|\*)?(?:\.\d+)?[lL]?[sdufgxeEi]', s)
def digits(s): return re.findall(r'\d+', s)

def main():
    src = load_sheet(os.path.join(os.path.dirname(__file__), 'labels_sheet.tsv'))
    files = sorted(glob.glob(os.path.join(os.path.dirname(__file__), 'labels_trans_*.json')))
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
            continue  # identity ok (kept-as-is)
        if brks(s) != brks(v):
            fails.append((k, f'breaks src={brks(s)} thai={brks(v)} :: {s[:50]!r} -> {v[:50]!r}'))
        if phs(s) != phs(v):
            fails.append((k, f'ph src={phs(s)} thai={phs(v)} :: {s[:50]!r} -> {v[:50]!r}'))
        if digits(s) != digits(v):
            fails.append((k, f'digits src={digits(s)} thai={digits(v)} :: {s[:60]!r} -> {v[:60]!r}'))
        if s.count('[') != v.count('[') or s.count(']') != v.count(']'):
            fails.append((k, f'brackets :: {s[:50]!r} -> {v[:50]!r}'))
        if s.count('(') != v.count('(') or s.count(')') != v.count(')'):
            fails.append((k, f'parens :: {s[:50]!r} -> {v[:50]!r}'))
        # translit-suspicion: thai must contain Thai script unless identity/ascii-only kept
        if re.search(r'[A-Za-z]{3,}', s) and not re.search(r'[฀-๿]', v) and not re.fullmatch(r'[\d\s%().+\-/:,\[\]<>a-zA-Z]*', v):
            fails.append((k, f'no-thai :: {s[:50]!r} -> {v[:50]!r}'))
    print(f'entries={len(trans)} fails={len(fails)}')
    for k, m in fails[:40]:
        print(' FAIL', k, m)
    return 1 if fails else 0

if __name__ == '__main__':
    sys.exit(main())

#!/usr/bin/env python3
"""Validate squest trans chunk files: completeness, brs count vs sheet, tokens, CJK, latin, tis-620.
Usage: python3 work/check_squest.py <start> <end_exclusive>
"""
import sys, re, json, glob

def unesc_sheet(t):
    out = []; j = 0
    while j < len(t):
        if t[j] == '\\' and j + 1 < len(t):
            n = t[j + 1]
            if n == '\\': out.append('\\'); j += 2; continue
            if n == 'r': out.append('\r'); j += 2; continue
            if n == 'n': out.append('\n'); j += 2; continue
            if n == 't': out.append('\t'); j += 2; continue
        out.append(t[j]); j += 1
    return ''.join(out)

def brs(s):
    return re.findall(r'\r\n|\n\r|\r|\n', s)

# precompiled guards (no backslashes inside f-string expressions; py3.11-safe)
GUARD_DBL = re.compile(r'\\[rn]')          # literal backslash+r/n = double-escaped junk

def max_break_run(s):
    """Longest run of ADJACENT line breaks; \\r\\n / \\n\\r count atomically as 1.
    (A quantified regex would backtrack and split pairs -> false positives.)"""
    best = cur = i = 0
    while i < len(s):
        if s.startswith('\r\n', i) or s.startswith('\n\r', i):
            cur += 1; i += 2
        elif s[i] in '\r\n':
            cur += 1; i += 1
        else:
            if cur > best: best = cur
            cur = 0; i += 1
    return max(best, cur)

start, end = int(sys.argv[1]), int(sys.argv[2])
lines = [l for l in open('work/squest_sheet.tsv', encoding='utf-8').read().split('\n') if l]
d = {}
for f in sorted(glob.glob('work/squest_trans_*.json')):
    d.update(json.load(open(f)))
errs = []
missing = [i for i in range(start, end) if str(i) not in d]
if missing: errs.append(f'MISSING {len(missing)}: {missing[:10]}')
for i in range(start, end):
    k = str(i)
    if k not in d: continue
    src = unesc_sheet(lines[i].partition('\t')[2])
    th = d[k]
    # GUARD 1 (fatal, abort now): single-backslash \r\n only — never double-escaped \\r\\n.
    # After json.load a double-escaped value contains literal backslash+'r'/'n' chars;
    # sheet sources contain zero literal backslashes, so any hit is corruption.
    if isinstance(th, str) and re.search(r'\\[rn]', th):
        print(f'ABORT {i}: double-escaped \\r\\n (must be single-backslash real CR/LF in JSON)')
        sys.exit(2)
    # GUARD 2 (fatal, abort now): no run of >3 consecutive line breaks (sheet max is 3).
    if isinstance(th, str) and max_break_run(th) > 3:
        print(f'ABORT {i}: break-run of {max_break_run(th)} consecutive line breaks (>3)')
        sys.exit(2)
    sb, tb = brs(src), brs(th)
    if len(tb) > len(sb):
        errs.append(f'{i}: EXCEEDS expected line breaks th={len(tb)} > src={len(sb)}')
    elif len(sb) != len(tb):
        errs.append(f'{i}: brs src={len(sb)} th={len(tb)}')
    if re.findall(r'\{N\}', src) != re.findall(r'\{N\}', th):
        errs.append(f'{i}: {{N}} mismatch')
    if re.search(r'[一-鿿가-힯Ѐ-ӿ]', th):
        errs.append(f'{i}: CJK/Hangul/Cyrillic')
    lat = re.findall(r'[A-Za-z]{3,}', th)
    if lat:
        errs.append(f'{i}: latin {lat}')
    if re.search(r'[().]', src) and src.count('(') != src.count(')'):
        pass  # sheet paren parity checked at authoring; per-row th parity:
    if th.count('(') != th.count(')'):
        errs.append(f'{i}: th paren {th.count("(")} vs {th.count(")")}')
    if th.count('[') != th.count(']'):
        errs.append(f'{i}: th bracket mismatch')
    if src.count('(') != th.count('('):
        errs.append(f'{i}: paren count src={src.count("(")} th={th.count("(")}')
    if src.count('[') != th.count('['):
        errs.append(f'{i}: bracket count src={src.count("[")} th={th.count("[")}')
    try:
        th.encode('tis-620')
    except Exception as e:
        errs.append(f'{i}: tis-620 {e}')
    for seg in re.split(r'\r\n', th):
        if seg and re.match(r'[ัิีึืุู่้๊๋์ฺ]', seg):
            errs.append(f'{i}: orphan-vowel start {seg[:20]!r}')
            break

if errs:
    print(f'FAIL {len(errs)}:')
    for e in errs[:60]: print(' ', e)
    sys.exit(1)
print(f'PASS rows {start}..{end-1} ({end-start})')

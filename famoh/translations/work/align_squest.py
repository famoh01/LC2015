#!/usr/bin/env python3
"""Align squest trans break counts to sheet with SAFETY:
- iteration cap (abort, never loop forever)
- insert empties only into content-content gaps (never stack beside an empty)
- post-asserts: exact count, max consecutive run <= 3
Usage: python3 work/align_squest.py <start> <end_exclusive>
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

def brs_count(s):
    return len(re.findall(r'\r\n|\n\r|\r|\n', s))

def max_run(s):
    best = cur = i = 0
    while i < len(s):
        if s.startswith('\r\n', i) or s.startswith('\n\r', i): cur += 1; i += 2
        elif s[i] in '\r\n': cur += 1; i += 1
        else:
            if cur > best: best = cur
            cur = 0; i += 1
    return max(best, cur)

def segs_of(s):
    parts = re.split(r'(\r\n|\n\r|\r|\n)', s)
    segs = []; cur = ''
    for i, pp in enumerate(parts):
        if i % 2 == 0: cur += pp
        else: segs.append(cur); cur = ''
    segs.append(cur)
    return segs  # len == breaks + 1

start, end = int(sys.argv[1]), int(sys.argv[2])
lines = [l for l in open('work/squest_sheet.tsv', encoding='utf-8').read().split('\n') if l]
files = sorted(glob.glob('work/squest_trans_*.json'))
allo = {}
for f in files:
    allo.update(json.load(open(f)))

CAP = 5000  # absolute iteration ceiling across the whole chunk
total_iters = 0
changed = 0
problems = []

for idx in range(start, end):
    k = str(idx)
    if k not in allo:
        continue
    src = unesc_sheet(lines[idx].partition('\t')[2])
    target = brs_count(src)
    v = re.sub(r'\r\n|\n\r|\r|\n', '\r\n', allo[k])  # normalize
    cur = brs_count(v)
    iters = 0
    while cur != target:
        iters += 1; total_iters += 1
        if iters > CAP or total_iters > CAP:
            problems.append(f'{idx}: ABORT runaway (cur={cur} target={target} iters={iters})')
            break
        segs = segs_of(v)
        if cur < target:
            # candidates: gap between two NON-EMPTY segs, not adjacent to an empty seg
            cands = []
            for i in range(len(segs) - 1):
                if segs[i].strip() and segs[i + 1].strip():
                    left_ok = (i - 1 < 0) or segs[i - 1].strip()
                    right_ok = (i + 2 > len(segs) - 1) or segs[i + 2].strip()
                    if left_ok and right_ok:
                        cands.append(i)
            if not cands:
                # relax: any content-content gap
                cands = [i for i in range(len(segs) - 1)
                         if segs[i].strip() and segs[i + 1].strip()]
            if not cands:
                problems.append(f'{idx}: cannot insert (no content-content gap)')
                break
            # pick the longest content pair (most room to split)
            i = max(cands, key=lambda i: len(segs[i]) + len(segs[i + 1]))
            a, b = segs[i], segs[i + 1]
            joined = a + ' ' + b
            mid = len(joined) // 2
            # split near middle at a space if possible, else sentence end, else hard
            sp = None
            for j in range(mid, len(joined)):
                if joined[j] == ' ': sp = j; break
            if sp is None:
                for j in range(mid, 0, -1):
                    if joined[j] == ' ': sp = j; break
            if sp is None:
                for j in range(mid, len(joined)):
                    if joined[j] in '.!?': sp = j + 1; break
            if sp is None:
                sp = mid
            segs[i:i + 2] = [joined[:sp].rstrip(), joined[sp:].lstrip()]
            v = '\r\n'.join(segs)
        else:
            # too many breaks: merge empties first, else the SHORTEST adjacent pair
            # (keeps long wrapped lines intact; avoids collapsing from the end)
            mi = None
            for i in range(len(segs) - 1):
                if not segs[i].strip() and not segs[i + 1].strip():
                    mi = i; break
            if mi is None:
                cands = [i for i in range(len(segs) - 1)
                         if not segs[i].strip() or not segs[i + 1].strip()]
                if cands:
                    mi = min(cands, key=lambda i: len(segs[i]) + len(segs[i + 1]))
            if mi is None:
                mi = min(range(len(segs) - 1),
                         key=lambda i: len(segs[i]) + len(segs[i + 1]))
            joiner = '' if not segs[mi].strip() or not segs[mi + 1].strip() else ' '
            segs[mi:mi + 2] = [segs[mi] + joiner + segs[mi + 1]]
            v = '\r\n'.join(segs)
        cur = brs_count(v)
    # post-asserts
    if brs_count(v) != target:
        if not any(p.startswith(f'{idx}:') for p in problems):
            problems.append(f'{idx}: count mismatch after align cur={brs_count(v)} target={target}')
        continue
    if max_run(v) > 3:
        problems.append(f'{idx}: run {max_run(v)} > 3 after align')
        continue
    if v != allo[k]:
        allo[k] = v
        changed += 1

if problems:
    print(f'ALIGN PROBLEMS {len(problems)}:')
    for p in problems[:30]:
        print(' ', p)
    sys.exit(1)

for f in files:
    dd = json.load(open(f))
    ch = False
    for kk in dd:
        if kk in allo and allo[kk] != dd[kk]:
            dd[kk] = allo[kk]; ch = True
    if ch:
        json.dump(dd, open(f, 'w'), ensure_ascii=False, indent=1)
print(f'aligned {changed} rows, iters={total_iters}')

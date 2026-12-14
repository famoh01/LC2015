#!/usr/bin/env python3
# strClient batch-2: apply hand-translated LABELS (work/labels_trans_*.json)
# and SENTENCE templates (work/sentences_trans_*.json) onto the live .lod.
# Base = current live file (preserves batch-1's 366 rows + 30 original-Thai rows).
# English source for audits = pristine mirror famoh/mirrors/strClient_th.lod.bak2.
# Record ids / order / count are never changed.
import struct, json, re, sys, os, glob, hashlib

ROOT = '/home/user/LC2015'
TR = os.path.join(ROOT, 'famoh/translations')
WORK = os.path.join(TR, 'work')
PRISTINE = os.path.join(ROOT, 'famoh/mirrors/strClient_th.lod.bak2')
SRC = os.path.join(ROOT, 'audit/LC2015/Client/Local/th/String/strClient_th.lod')
MIRRORS = [
    os.path.join(ROOT, 'famoh/mirrors/strClient_th.lod.mirror'),
    os.path.join(ROOT, 'audit/LC2015/Client/Local/th/StringUSA/strClient_th.lod'),
]

def load_lod(p):
    b = open(p, 'rb').read()
    hdr = b[:8]
    recs = []
    o = 8
    while o < len(b):
        rid, = struct.unpack('<I', b[o:o+4]); o += 4
        l, = struct.unpack('<I', b[o:o+4]); o += 4
        recs.append([rid, b[o:o+l]]); o += l
    assert o == len(b)
    return hdr, recs

def esc(s):  # worksheet escape: \ -> \\, CR -> \r, LF -> \n, TAB -> \t
    return s.replace('\\', '\\\\').replace('\r', '\\r').replace('\n', '\\n').replace('\t', '\\t')

def unesc(s):
    out, i = [], 0
    while i < len(s):
        c = s[i]
        if c == '\\' and i + 1 < len(s):
            n = s[i+1]
            if n == 'r': out.append('\r'); i += 2; continue
            if n == 'n': out.append('\n'); i += 2; continue
            if n == 't': out.append('\t'); i += 2; continue
            if n == '\\': out.append('\\'); i += 2; continue
        out.append(c); i += 1
    return ''.join(out)

def template(t):
    s = t.replace('%I64d', '{IQ}').replace('%s', '{S}').replace('%d', '{D}').replace('%%', '{P}')
    return re.sub(r'\d+', '{N}', s)

def fill(tmpl_thai, src):
    out = tmpl_thai
    nums = re.findall(r'\d+', src)
    it = iter(nums)
    out = re.sub(r'\{N\}', lambda m: next(it, '?'), out)
    out = out.replace('{IQ}', '%I64d').replace('{S}', '%s').replace('{D}', '%d').replace('{P}', '%%')
    return out

def phs(s):
    return re.findall(r'%%|%[+\-]?(?:\d+|\*)?(?:\.\d+)?[lL]?[sdufgxeEi]', s)

def brks(s):
    return re.findall(r'\r\n|\n\r|\r|\n', s)

def audit_row(en, th, set_name):
    """Return None if ok else reason. Mirrors work/audit_labels.py checks."""
    if th == en:
        # identity allowed: placeholder/acronym/brand rows kept as-is (labels),
        # and pure non-word rows; never for a real English sentence.
        if set_name == 'sentences' and re.search(r'[A-Za-z]{3,}', en):
            return 'identity-on-english'
        return None
    if phs(en) != phs(th):
        return 'ph %s != %s' % (phs(en), phs(th))
    if brks(en) != brks(th):
        return 'breaks src=%s th=%s' % (brks(en), brks(th))
    if re.findall(r'\d+', en) != re.findall(r'\d+', th):
        return 'digits %s != %s' % (re.findall(r'\d+', en), re.findall(r'\d+', th))
    if en.count('[') != th.count('[') or en.count(']') != th.count(']'):
        return 'brackets'
    if en.count('(') != th.count('(') or en.count(')') != th.count(')'):
        return 'parens'
    if re.search(r'[A-Za-z]{3,}', en) and not any('\u0e00' <= c <= '\u0e7f' for c in th) \
            and not re.fullmatch(r'[\d\s%().+\-/:,\[\]<>a-zA-Z]*', th):
        return 'no-thai'
    # glossary blacklist: these English terms must never survive in applied Thai
    for bad in ('KRIS', 'Kris', 'Attack', 'Trade', 'Server', 'Channel', 'Inventory'):
        if bad in th:
            return 'glossary:%s' % bad
    try:
        th.encode('tis-620')
    except Exception as e:
        return 'encode:%s' % e
    return None

def main():
    hdr, base = load_lod(SRC)            # live base (keeps existing Thai rows)
    _, prist = load_lod(PRISTINE)        # english source for audits
    assert [r for r, _ in base] == [r for r, _ in prist], 'id set mismatch live vs pristine'
    pmap = dict((r, b) for r, b in prist)
    bmap = dict((r, b) for r, b in base)

    # ---- labels ----
    lab_idx2ids = json.load(open(os.path.join(WORK, 'labels_idx2ids.json')))
    lab_key2idx = json.load(open(os.path.join(WORK, 'labels_key2idx.json')))
    lab_idx2text = {int(v): k for k, v in lab_key2idx.items()}
    lab_trans = {}
    for f in sorted(glob.glob(os.path.join(WORK, 'labels_trans_*.json'))):
        for k, v in json.load(open(f)).items():
            lab_trans[int(k)] = v
    # ---- sentences ----
    sen_idx2ids = json.load(open(os.path.join(WORK, 'sents_idx2ids.json')))
    sen_idx2tmpl = json.load(open(os.path.join(WORK, 'sents_idx2tmpl.json')))
    sen_trans = {}
    for f in sorted(glob.glob(os.path.join(WORK, 'sentences_trans_*.json'))):
        for k, v in json.load(open(f)).items():
            sen_trans[int(k)] = v

    trans, fails, done_lab_rows, done_sen_rows = {}, [], 0, 0
    for idx_s, ids in lab_idx2ids.items():
        idx = int(idx_s)
        if idx not in lab_trans:
            continue
        en = lab_idx2text[idx]
        th = lab_trans[idx]
        for rid in ids:
            row_en = pmap[rid].decode('tis-620', 'replace')
            r = audit_row(row_en, th, "labels")
            if r:
                fails.append({'set': 'labels', 'idx': idx, 'id': rid, 'why': r,
                              'en': row_en[:70], 'th': th[:70]})
                continue
            trans[rid] = th.encode('tis-620')
            done_lab_rows += 1

    for idx_s, ids in sen_idx2ids.items():
        idx = int(idx_s)
        if idx not in sen_trans:
            continue
        en_tmpl = sen_idx2tmpl[idx_s]
        for rid in ids:
            row_en = pmap[rid].decode('tis-620', 'replace')
            if template(row_en) != en_tmpl:
                fails.append({'set': 'sents', 'idx': idx, 'id': rid, 'why': 'tmpl-drift',
                              'en': row_en[:70]})
                continue
            th = fill(sen_trans[idx], row_en)
            r = audit_row(row_en, th, "sentences")
            if r:
                fails.append({'set': 'sents', 'idx': idx, 'id': rid, 'why': r,
                              'en': row_en[:70], 'th': th[:70]})
                continue
            trans[rid] = th.encode('tis-620')
            done_sen_rows += 1

    if fails:
        print('AUDIT FAILS:', len(fails))
        for f in fails[:40]:
            print('  FAIL', f)
        json.dump(fails, open(os.path.join(WORK, 'batch2_audit_fails.json'), 'w'),
                  ensure_ascii=False, indent=1)
        print('ABORT: nothing written')
        return 1

    out = bytearray(hdr)
    for rid, b in base:
        nb = trans.get(rid, b)
        out += struct.pack('<II', rid, len(nb)) + nb
    out = bytes(out)
    open(SRC, 'wb').write(out)
    for dst in MIRRORS:
        open(dst, 'wb').write(out)
    sha = hashlib.sha256(out).hexdigest()
    print('sha256', sha)

    # verify id order / count / end-exact
    hdr2, recs2 = load_lod(SRC)
    assert [r for r, _ in recs2] == [r for r, _ in base] and len(recs2) == 7207
    for dst in MIRRORS:
        assert open(dst, 'rb').read() == out, 'mirror mismatch: ' + dst
    print('verify: ids/order/counts intact (7207), 2 mirrors byte-identical, end-exact')

    # 10 sample entries
    print('10 sample entries:')
    sample_ids = sorted(trans)[:10]
    for rid in sample_ids:
        print('  %d: %r -> %s' % (rid, pmap[rid].decode('tis-620', 'replace')[:44],
                                  trans[rid].decode('tis-620')[:44]))

    # remaining = all label+sentence rows still not Thai
    lab_all = sorted(i for ids in lab_idx2ids.values() for i in ids)
    sen_all = sorted(i for ids in sen_idx2ids.values() for i in ids)
    remaining_lab = [i for i in lab_all if not any('\u0e00' <= c <= '\u0e7f'
                     for c in bmap[i].decode('tis-620', 'replace')) or i in trans]
    # remaining after this run = rows in sets that were not translated this run
    rem_lab = sorted(set(lab_all) - set(trans))
    rem_sen = sorted(set(sen_all) - set(trans))
    report = {
        'file': 'audit/LC2015/Client/Local/th/String/strClient_th.lod',
        'sha256': sha,
        'labels': {'done_rows_this_run': done_lab_rows,
                   'total_rows': len(lab_all),
                   'unique_total': len(lab_idx2ids),
                   'unique_translated': len(lab_trans),
                   'remaining_ids': rem_lab},
        'sentences': {'done_rows_this_run': done_sen_rows,
                      'total_rows': len(sen_all),
                      'unique_total': len(sen_idx2ids),
                      'unique_translated': len(sen_trans),
                      'remaining_ids': rem_sen},
        'quarantined': 0,
        'audit_fails': 0,
    }
    json.dump(report, open(os.path.join(WORK, 'batch2_report.json'), 'w'),
              ensure_ascii=False, indent=1)
    print('SUMMARY: labels %d/%d rows (%d/%d unique) | sentences %d/%d rows (%d/%d unique) | quarantined 0'
          % (done_lab_rows, len(lab_all), len(lab_trans), len(lab_idx2ids),
             done_sen_rows, len(sen_all), len(sen_trans), len(sen_idx2ids)))
    print('remaining label ids:', len(rem_lab), '| remaining sentence ids:', len(rem_sen))
    print('report -> work/batch2_report.json')
    print('BATCH2_DONE')
    return 0

if __name__ == '__main__':
    sys.exit(main())

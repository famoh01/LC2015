import struct, glob, os, sys

def crack(path):
    data = open(path, 'rb').read()
    hdr = struct.unpack('<II', data[:8])
    for nf in range(2, 11):
        o = 8; n = 0; ok = True
        try:
            while o < len(data):
                rid, = struct.unpack('<I', data[o:o+4]); o += 4
                for f in range(nf):
                    l, = struct.unpack('<I', data[o:o+4]); o += 4
                    if l > len(data): ok = False; break
                    o += l
                if not ok: break
                n += 1
            if ok and o == len(data) and n > 0:
                return nf, n, hdr
        except Exception:
            pass
    return None, None, hdr

def parse(path, nf):
    data = open(path, 'rb').read()
    o = 8; recs = []
    while o < len(data):
        rid, = struct.unpack('<I', data[o:o+4]); o += 4
        fs = []
        for f in range(nf):
            l, = struct.unpack('<I', data[o:o+4]); o += 4
            fs.append(data[o:o+l]); o += l
        recs.append((rid, fs))
    return recs

def classify(txt):
    if not txt.strip(b'\0').strip(): return 'empty'
    t = txt.rstrip(b'\0')
    if any(c >= 0x80 for c in t): return 'nonlatin'
    if any((64 < c < 91) or (96 < c < 123) for c in t): return 'english'
    return 'other'

def matrix(folder, label):
    print(f'#### {label}: {folder}')
    tot_en = 0
    for p in sorted(glob.glob(folder + '/*.lod')):
        nf, n, hdr = crack(p)
        name = os.path.basename(p)
        if nf is None:
            print(f'{name:28s} GRAMMAR-UNKNOWN hdr={hdr}')
            continue
        recs = parse(p, nf)
        en = nl = emp = oth = 0
        for rid, fs in recs:
            for b in fs:
                c = classify(b)
                if c == 'english': en += 1
                elif c == 'nonlatin': nl += 1
                elif c == 'empty': emp += 1
                else: oth += 1
        nfields = len(recs[0][1]) if recs else 0
        print(f'{name:28s} nf={nf} hdr={hdr} parsed={len(recs)} fields={nfields} english={en} nonlatin={nl} empty={emp} other={oth}')
        if name.startswith('strClient'): tot_en = en
    print(f'>>> strClient english-fields total for {label}: {tot_en}')

base = '/home/user/audit/LC2015/Client/Local'
matrix(base + '/th/String', 'th/String')
matrix(base + '/th/StringUSA', 'th/StringUSA')
print()
print('#### VALIDATION vs Russian set (heuristic: >=0x80 byte = non-Latin/translated)')
matrix(base + '/ru/String', 'ru/String')
print('MATRIX_DONE')

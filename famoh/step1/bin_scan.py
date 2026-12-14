import sys, glob
PAT = [b't_string', b'a_string_thai', b'a_string', b't_string_index']
def scan(path):
    print(f'== {path}', flush=True)
    counts = {p: 0 for p in PAT}
    ctx = {p: [] for p in PAT}
    CH = 1 << 20
    overlap = 96
    prev = b''
    off = 0
    with open(path, 'rb') as f:
        while True:
            blk = f.read(CH)
            if not blk:
                break
            data = prev + blk
            base = off - len(prev)
            for p in PAT:
                st = 0
                while True:
                    i = data.find(p, st)
                    if i < 0:
                        break
                    gi = base + i
                    if i < len(prev):
                        st = i + 1
                        continue  # hit belongs to previous block's overlap; already counted
                    counts[p] += 1
                    if len(ctx[p]) < 5:
                        lo, hi = max(0, i-55), min(len(data), i+65)
                        frag = data[lo:hi]
                        txt = ''.join(chr(c) if 32 <= c < 127 else '.' for c in frag)
                        ctx[p].append((gi, txt))
                    st = i + 1
            prev = blk[-overlap:] if len(blk) >= overlap else blk
            off += len(blk)
    for p in PAT:
        print(f'   {p.decode()}: {counts[p]}', flush=True)
        for gi, txt in ctx[p]:
            print(f'      @{gi}: {txt}', flush=True)

targets = [
    '/home/user/famoh/server/Connector/Connector',
    '/home/user/famoh/server/LoginServer/LoginServer',
    '/home/user/famoh/server/Helper/Helper',
    '/home/user/famoh/server/SubHelper/SubHelper',
    '/home/user/famoh/server/Messenger/Messenger',
    '/home/user/famoh/server/GameServer/ch1/GameServer_d',
    '/home/user/famoh/server/GameServer/ch1/GameServer',
]
import os
for t in targets:
    if os.path.exists(t):
        scan(t)
    else:
        print(f'== MISSING {t}', flush=True)
print('SCAN_DONE', flush=True)

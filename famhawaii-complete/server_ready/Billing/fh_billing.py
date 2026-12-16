#!/usr/bin/env python3
# Fam Hawaii - Cash (billing) server for the Thai LC_TLD Connector (USE_TENTER_BILLING).
# The original Tenter billing server was never shipped, so the cash shop showed "System error"
# and cash 0. This small server speaks the exact TLD protocol the Connector expects
# (Connector/BillingClient_TLD.cpp, BillCmdMsg_TLD.cpp) and keeps each account's cash in
#   <auth db>.fh_cash  (a_user_index, a_idname, a_cash)
# Prices are always taken from the server catalog (<data db>.t_catalog.a_cash), never from the client.
# Packet: header 12 bytes (u16 reliable, u32 seq, u16 id, i32 size; big-endian) + body
#         body[0] = message type, ints big-endian, strings NUL-terminated.
import os, socket, struct, subprocess, sys, threading, time, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENV = {}
for line in open(os.path.join(ROOT, 'config', 'famhawaii.env'), encoding='utf-8'):
    line = line.strip()
    if line and not line.startswith('#') and '=' in line:
        k, v = line.split('=', 1); ENV[k.strip()] = v.strip().strip('"')
HOST = ENV.get('FH_DB_HOST', '127.0.0.1'); USER = ENV['FH_DB_USER']; PW = ENV['FH_DB_PASSWORD']
AUTH = ENV.get('FH_DB_AUTH'); DATA = ENV.get('FH_DB_DATA')
PORT = int(ENV.get('FH_BILLING_PORT', '8888'))
START_CASH = int(ENV.get('FH_START_CASH', '0'))
LOG = open(os.path.join(ROOT, 'LogFiles', 'Billing.log'), 'a', buffering=1, encoding='utf-8')
DBLOCK = threading.Lock()

def log(*a):
    s = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S ') + ' '.join(str(x) for x in a)
    LOG.write(s + '\n'); print(s, flush=True)

def sql(q):
    with DBLOCK:
        r = subprocess.run(['mysql', '-h', HOST, '-u', USER, '-N', '-B', '-e', q],
                           env=dict(os.environ, MYSQL_PWD=PW), capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr.strip())
    return [l.split('\t') for l in r.stdout.splitlines() if l]

def init_db():
    sql(f"CREATE TABLE IF NOT EXISTS `{AUTH}`.fh_cash (a_user_index INT UNSIGNED NOT NULL PRIMARY KEY,"
        f" a_idname VARCHAR(64) NOT NULL DEFAULT '', a_cash INT NOT NULL DEFAULT 0,"
        f" a_updated TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP, KEY(a_idname))")
    sql(f"CREATE TABLE IF NOT EXISTS `{AUTH}`.fh_cash_log (a_index INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,"
        f" a_user_index INT UNSIGNED NOT NULL, a_change INT NOT NULL, a_balance INT NOT NULL,"
        f" a_reason VARCHAR(255) NOT NULL DEFAULT '', a_date DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP)")

def balance(uidx, idname=''):
    uidx = int(uidx)
    idn = ''.join(c for c in idname if c.isalnum() or c == '_')[:64]
    sql(f"INSERT IGNORE INTO `{AUTH}`.fh_cash (a_user_index,a_idname,a_cash) VALUES ({uidx},'{idn}',{START_CASH})")
    if idn:
        sql(f"UPDATE `{AUTH}`.fh_cash SET a_idname='{idn}' WHERE a_user_index={uidx} AND a_idname<>'{idn}'")
    r = sql(f"SELECT a_cash FROM `{AUTH}`.fh_cash WHERE a_user_index={uidx}")
    return int(r[0][0]) if r else 0

def price(ctids):
    ids = [int(c) for c in ctids if int(c) > 0]
    if not ids:
        return None
    r = dict((int(a), int(b)) for a, b in sql(
        f"SELECT a_ctid,a_cash FROM `{DATA}`.t_catalog WHERE a_enable=1 AND a_ctid IN ({','.join(map(str, set(ids)))})"))
    if any(i not in r for i in ids):
        return None
    return sum(r[i] for i in ids)

class Reader:
    def __init__(s, b): s.b = b; s.p = 1
    def uc(s): v = s.b[s.p]; s.p += 1; return v
    def i(s): v = struct.unpack_from('>i', s.b, s.p)[0]; s.p += 4; return v
    def str(s):
        e = s.b.index(0, s.p); v = s.b[s.p:e].decode('latin-1'); s.p = e + 1; return v

def pack(mtype, parts):
    body = bytes([mtype])
    for kind, v in parts:
        if kind == 'uc': body += bytes([v & 255])
        elif kind == 'i': body += struct.pack('>i', v)
        elif kind == 's': body += v.encode('latin-1') + b'\0'
    return struct.pack('>HIHi', 0x0181, 0, 0, len(body)) + body

def handle(b):
    t = b[0]; r = Reader(b)
    if t == 1:   # BM_CONNECT
        log('Connector connected', r.str(), 'server', r.uc(), 'game', r.uc()); return None
    if t == 2:   # CASHBALANCE_REQ
        gid = r.uc(); uidx = r.i(); idn = r.str(); cp = r.i()
        try: cash = balance(uidx, idn); rc = 0
        except Exception as e: log('DB error', e); cash = 0; rc = 4
        return pack(3, [('uc', rc), ('uc', gid), ('i', uidx), ('i', cp), ('i', cash)])
    if t == 4:   # CANBUY_REQ
        gid = r.uc(); uidx = r.i(); idn = r.str(); cp = r.i(); n = r.uc()
        ct = [r.i() for _ in range(n)]; req = r.i()
        try:
            cash = balance(uidx, idn); p = price(ct)
            rc = 3 if p is None else (1 if cash < p else 0)
        except Exception as e: log('DB error', e); cash = 0; rc = 4
        log('CANBUY user', uidx, idn, 'ct', ct, 'price', p if rc != 4 else '?', 'client', req, 'cash', cash, 'rc', rc)
        return pack(5, [('uc', rc), ('uc', gid), ('i', uidx), ('i', cp), ('uc', n)] + [('i', c) for c in ct] + [('i', cash)])
    return None

def buy_safe(b):
    # BUY must not succeed when the balance is too low: do the check + deduction atomically.
    r = Reader(b); serial = r.i(); r.uc(); uidx = r.i(); idn = r.str()
    r.i(); r.str(); n = r.uc(); ct = [r.i() for _ in range(n)]
    p = price(ct)
    if p is None: return 3
    rows = sql(f"UPDATE `{AUTH}`.fh_cash SET a_cash=a_cash-{p} WHERE a_user_index={int(uidx)} AND a_cash>={p}; SELECT ROW_COUNT()")
    return 0 if rows and rows[-1][0] == '1' else 1

def handle_buy(b):
    t = b[0]; r = Reader(b)
    serial = r.i(); gid = r.uc(); uidx = r.i(); idn = r.str(); cp = r.i(); ip = r.str(); n = r.uc()
    ct = [r.i() for _ in range(n)]
    try:
        balance(uidx, idn)
        rc = buy_safe(b)
        cash = balance(uidx, idn)
        if rc == 0:
            sql(f"INSERT INTO `{AUTH}`.fh_cash_log (a_user_index,a_change,a_balance,a_reason) VALUES"
                f" ({int(uidx)},{-price(ct)},{cash},'buy serial {int(serial)} ct {','.join(map(str, ct))}')")
    except Exception as e:
        log('DB error', e); cash = 0; rc = 4
    log('BUY user', uidx, idn, 'serial', serial, 'ct', ct, 'cash', cash, 'rc', rc)
    return pack(7, [('i', serial), ('uc', rc), ('uc', gid), ('i', uidx), ('i', cp), ('uc', n)] + [('i', c) for c in ct] + [('i', cash)])

def recvall(c, n):
    d = b''
    while len(d) < n:
        x = c.recv(n - len(d))
        if not x: raise ConnectionError('closed')
        d += x
    return d

def client(c, addr):
    log('connection from', addr)
    try:
        while True:
            h = recvall(c, 12)
            size = struct.unpack('>HIHi', h)[3]
            if size <= 0 or size > 65536: raise ConnectionError('bad size %d' % size)
            b = recvall(c, size)
            out = handle_buy(b) if b[0] == 6 else handle(b)
            if out: c.sendall(out)
    except Exception as e:
        log('connection closed', addr, e)
    finally:
        c.close()

def main():
    for _ in range(30):
        try: init_db(); break
        except Exception as e: log('waiting for MariaDB:', e); time.sleep(2)
    s = socket.socket(); s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(('127.0.0.1', PORT)); s.listen(8)
    log('Fam Hawaii cash server listening on 127.0.0.1:%d' % PORT)
    while True:
        c, a = s.accept()
        threading.Thread(target=client, args=(c, a), daemon=True).start()

if __name__ == '__main__':
    main()

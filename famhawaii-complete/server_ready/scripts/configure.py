#!/usr/bin/env python3
"""Render every newStobm.bin of Fam Hawaii from config/famhawaii.env.

Layout and keys follow the original working November-2018 ServerRelease configuration
(same section/key names, same 38-zone list the original operators actually ran), with
secrets, foreign IP ranges and legacy account exceptions removed.
"""
import ipaddress, os, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Zones loaded by the original running GameServer (identical in all 6 original GameServer logs).
# 13 (Dungeon3 PvP) and 16 (Egeha PK) are absent because their map files are missing/corrupt in
# the existing release; 26-28 were also not run by the original operators.
ZONES = [0,1,2,3,4,5,6,7,8,9,10,11,12,14,15,17,18,19,20,21,22,23,24,25,
         29,30,31,32,33,34,35,36,37,38,39,40,41,42]


def load_env(path):
    env = {}
    for line in path.read_text(encoding='utf-8').splitlines():
        line = line.strip()
        if not line or line.startswith('#') or '=' not in line:
            continue
        k, v = line.split('=', 1)
        v = v.strip()
        if len(v) >= 2 and v[0] == v[-1] and v[0] in '"\'':
            v = v[1:-1]
        env[k.strip()] = v
    return env


def channels(env):
    """FH_CHANNELS = จำนวนห้อง (แชนแนล) 1-8. ห้อง k ใช้พอร์ต FH_GAME_PORT + (k-1)*10 -> 4101, 4111, 4121, 4131"""
    n = int(env.get('FH_CHANNELS', '4') or 4)
    return max(1, min(8, n))


def ch_port(env, k):
    return int(env['FH_GAME_PORT']) + (k - 1) * 10


def ch_dir(k):
    return 'GameServer' if k == 1 else f'GameServer_ch{k}'


def db(section, env, name_key):
    return (f"[{section}]\nIP={env['FH_DB_HOST']}\nDBName={env[name_key]}\n"
            f"User={env['FH_DB_USER']}\nPassword={env['FH_DB_PASSWORD']}\n\n")


def render(env):
    loop = '127.0.0.1'
    e = env
    N = channels(e)
    out = {}
    out['Messenger/newStobm.bin'] = f"[Server]\nIP={loop}\nPort={e['FH_MESSENGER_PORT']}\n"
    out['Helper/newStobm.bin'] = (f"[Server]\nNumber=1\nIP={loop}\nPort={e['FH_HELPER_PORT']}\n\n"
                                  + db('Char DB', e, 'FH_DB_CHAR'))
    out['SubHelper/newStobm.bin'] = (
        f"[Server]\nNumber=1\nIP={loop}\nPort={e['FH_SUBHELPER_PORT']}\nUserPort={e['FH_USERSERVER_PORT']}\nMAXSIZE=1000\n\n"
        f"[Messenger Server]\nIP={loop}\nPort={e['FH_MESSENGER_PORT']}\n\n"
        + db('Data DB', e, 'FH_DB_DATA') + db('Char DB', e, 'FH_DB_CHAR') + db('Post DB', e, 'FH_DB_POST'))
    out['Connector/newStobm.bin'] = (
        f"[Server]\nNumber=1\nMaxSubServer={N}\nIP={loop}\nPort={e['FH_CONNECTOR_PORT']}\n\n"
        f"[GameServer]\nForceEx=1\n"
        + ''.join(f"EX_IP_{k}={e['FH_PUBLIC_IP']}\nEX_PORT_{k}={ch_port(e, k)}\n" for k in range(1, N + 1)) + "\n"
        + db('User DB', e, 'FH_DB_AUTH') + db('Auth DB', e, 'FH_DB_AUTH') + db('Event DB', e, 'FH_DB_AUTH')
        # Cash shop: Billing/fh_billing.py (started by famhawaii.sh before the Connector)
        + f"[Billing Server]\nIP=127.0.0.1\nPort={e.get('FH_BILLING_PORT', '8888')}\n")
    out['Login/newStobm.bin'] = (
        f"[Server]\nNo=1\nIP=ALL\nPort={e['FH_LOGIN_PORT']}\nAllowExternalIP=TRUE\n\n"
        + db('User DB', e, 'FH_DB_AUTH') + db('Data DB', e, 'FH_DB_DATA') + db('Auth DB', e, 'FH_DB_AUTH')
        + f"[Messenger Server]\nIP={loop}\nPort={e['FH_MESSENGER_PORT']}\n\n"
        + f"[Connector Server]\nCount=1\n\n[Connector_0]\nNumber=1\nMaxSubNumber={N}\nIP={loop}\nPort={e['FH_CONNECTOR_PORT']}\n\n"
        + "[Block IP]\nNumber=0\n\n[Block Band]\nNumber=0\n")
    zones = ''.join(f"[Zone_{i}]\nNo={z}\nRemote=FALSE\n\n" for i, z in enumerate(ZONES))
    for k in range(1, N + 1):
      out[f'{ch_dir(k)}/data/newStobm.bin'] = (
        f"[Server]\nNumber=1\nSubNumber={k}\nIP=0.0.0.0\nPort={ch_port(e, k)}\nAllowExternalIP=TRUE\n"
        f"HARDCORE=0\nSPEED_SERVER=0\nIntergrationServer=0\nNON_PK={e.get('FH_NON_PK','FALSE')}\nFREE_PK=FALSE\n\n"
        + db('Char DB', e, 'FH_DB_CHAR') + db('Data DB', e, 'FH_DB_DATA') + db('Catalog DB', e, 'FH_DB_DATA')
        + db('Auth DB', e, 'FH_DB_AUTH') + db('Post DB', e, 'FH_DB_POST')
        + f"[Connector Server]\nIP={loop}\nPort={e['FH_CONNECTOR_PORT']}\n\n"
        + f"[Messenger Server]\nIP={loop}\nPort={e['FH_MESSENGER_PORT']}\n\n"
        + f"[Helper Server]\nIP={loop}\nPort={e['FH_HELPER_PORT']}\n\n"
        + f"[SubHelper Server]\nIP={loop}\nPort={e['FH_SUBHELPER_PORT']}\n\n"
        + f"[User Server]\nIP={loop}\nPort={e['FH_USERSERVER_PORT']}\n\n"
        + "[Block IP]\nNumber=0\n\n[Block Band]\nNumber=0\n\n"
        + f"[Zones]\nCount={len(ZONES)}\n\n" + zones)
    return out


def detect_public_ip():
    """FH_PUBLIC_IP=auto: ask public 'what is my IP' services, then fall back to the NIC address."""
    import urllib.request, socket
    for url in ('https://api.ipify.org', 'https://checkip.amazonaws.com', 'https://ifconfig.me/ip', 'https://ipv4.icanhazip.com'):
        try:
            ip = urllib.request.urlopen(url, timeout=5).read().decode().strip()
            ipaddress.IPv4Address(ip)
            return ip
        except Exception:
            pass
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.connect(('8.8.8.8', 53)); ip = s.getsockname()[0]; s.close()
        return ip
    except Exception:
        return '127.0.0.1'


def make_channel_dirs(n):
    """ห้อง 2..n: โฟลเดอร์ GameServer_chK ใช้ไฟล์โปรแกรม/ข้อมูลร่วมกับ GameServer (symlink) มีแค่ newStobm.bin ของตัวเอง"""
    src = ROOT / 'GameServer'
    for k in range(2, n + 1):
        d = ROOT / f'GameServer_ch{k}'
        (d / 'data').mkdir(parents=True, exist_ok=True)
        for f in src.iterdir():
            if f.name == 'data': continue
            t = d / f.name
            if not t.exists() and not t.is_symlink(): t.symlink_to(Path('..') / 'GameServer' / f.name)
        for f in (src / 'data').iterdir():
            if f.name == 'newStobm.bin': continue
            t = d / 'data' / f.name
            if not t.exists() and not t.is_symlink(): t.symlink_to(Path('../..') / 'GameServer' / 'data' / f.name)


def main():
    envfile = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / 'config/famhawaii.env'
    if not envfile.exists():
        sys.exit(f'Missing {envfile}. Copy config/famhawaii.env.example first.')
    env = load_env(envfile)
    if not env.get('FH_DB_PASSWORD'):
        sys.exit('FH_DB_PASSWORD is empty: run scripts/setup_database.sh first (it generates one).')
    if os.environ.get('FH_PUBLIC_IP_OVERRIDE'):
        env['FH_PUBLIC_IP'] = os.environ['FH_PUBLIC_IP_OVERRIDE']
    if env.get('FH_PUBLIC_IP', 'auto').strip().lower() in ('', 'auto'):
        env['FH_PUBLIC_IP'] = detect_public_ip()
        print('FH_PUBLIC_IP=auto -> detected', env['FH_PUBLIC_IP'])
    ipaddress.IPv4Address(env['FH_PUBLIC_IP'])  # the client needs a literal IPv4 (GameServer binds 0.0.0.0)
    for k in ['FH_DB_PASSWORD', 'FH_DB_USER']:
        if any(c in env[k] for c in '\r\n[]='):
            sys.exit(f'{k} contains an unsupported character')
    make_channel_dirs(channels(env))
    for rel, text in render(env).items():
        p = ROOT / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding='utf-8')
        os.chmod(p, 0o600)
        print('wrote', rel)
    print(f"Players must connect to {env['FH_PUBLIC_IP']}:{env['FH_LOGIN_PORT']} (client sl.dta).")
    print('Channels:', channels(env), 'ports', ' '.join(str(ch_port(env, k)) for k in range(1, channels(env) + 1)))


if __name__ == '__main__':
    main()

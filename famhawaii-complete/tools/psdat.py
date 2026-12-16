import struct,sys,re
SEED=b';!k.az"MAEjhgasbube18340-fZ,;asAOJM.joqwAsefFsFjd'
def dec(b):
    n=struct.unpack('<i',b[:4])[0]; s=b[4:4+n]; o=bytearray()
    for i in range(n):
        sh=8-((n-i)%8+1); v=s[i]^SEED[(n+23*i)%49]; v=((v<<16)<<sh)&0xFFFFFFFF
        v=(v&0x00FF0000)|((v&0xFF000000)>>8); o.append((v>>16)&255)
    return bytes(o)
def enc(t):
    n=len(t); o=bytearray()
    for i in range(n):
        sh=(n-i)%8+1; v=t[i]<<sh; v=(v&0xFF)|((v&0xFF00)>>8); o.append((v&255)^SEED[(n+23*i)%49])
    return struct.pack('<i',n)+bytes(o)
p=sys.argv[1]; t=dec(open(p,'rb').read())
print(re.findall(rb'g_iCountry=\(INDEX\)\d+',t))
if len(sys.argv)>2:
    t=re.sub(rb'g_iCountry=\(INDEX\)\d+',b'g_iCountry=(INDEX)'+sys.argv[2].encode(),t)
    assert dec(enc(t))==t; open(p,'wb').write(enc(t)); print('set',sys.argv[2])

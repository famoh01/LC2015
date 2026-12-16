# Generates repl.h : list of (find, replace) byte strings (cp874) for the Lua proxy
INIT = (
    'pcall(function() '
    'local f={FontName="Tahoma",FontScript=222}; '
    'Button.SetText("EXIT","ออก"); Button.SetText("SETTINGS","ตั้งค่า"); Button.SetText("START","เริ่มเกม"); '
    'Button.SetProperties("EXIT",f); Button.SetProperties("SETTINGS",f); Button.SetProperties("START",f); '
    'Paragraph.SetText("Paragraph2","LastChaos"); '
    'Paragraph.SetText("Status","กำลังเชื่อมต่อ..."); Paragraph.SetProperties("Status",f); '
    'Progress.SetProperties("Progress",f); '
    'end); '
)

R = [
    # status text during unzip -> only download %
    ('UnzipPercent.."% Completed | Unzipping File: "..FilePath.." ("..Percentage.."%)"', '"ดาวน์โหลด 100%"'),
    # status text during download -> only download %
    ('tblData.Percent.."% "..Status', '"ดาวน์โหลด "..tblData.Percent.."%"'),
    ('"Update Completed!"', '"ดาวน์โหลด 100%  พร้อมเล่น"'),
    # buttons
    ('"START", "Start Game"', '"START", "เริ่มเกม"'),
    ('"START", "Pause"', '"START", "หยุดชั่วคราว"'),
    ('"START", "Resume"', '"START", "ดาวน์โหลดต่อ"'),
    ('"START", "Retry"', '"START", "ลองใหม่"'),
    ('"START", "Repairing"', '"START", "กำลังซ่อม"'),
    # inject Thai captions/fonts when a style page is shown
    ('WKE.LoadURL("Web", HostIP..', INIT + 'WKE.LoadURL("Web", HostIP..'),
]

def cstr(b):
    return '"' + ''.join('\\x%02x' % c for c in b) + '"'

with open('repl.h', 'w') as f:
    f.write('static const struct { const char *a; int al; const char *b; int bl; } REPL[] = {\n')
    for a, b in R:
        A = a.encode('cp874'); B = b.encode('cp874')
        f.write('  {%s,%d,%s,%d},\n' % (cstr(A), len(A), cstr(B), len(B)))
    f.write('};\n#define NREPL %d\n' % len(R))
print('ok', len(R))

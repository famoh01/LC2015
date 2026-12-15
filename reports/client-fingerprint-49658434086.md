# Client fingerprint (round 2)

- extracted `Lastchaos Reborn/Bin/Nksp.exe` (698880 B)
- extracted `Lastchaos Reborn/Bin/Engine.dll` (19077632 B)
- extracted `Lastchaos Reborn/Bin/GameMP.dll` (100864 B)
- extracted `Lastchaos Reborn/Bin/EntitiesMP.dll` (2889216 B)
- extracted `Lastchaos Reborn/Data/Etc/Setting.ini` (2851 B)
- extracted `Lastchaos Reborn/Data/Interface/xml/server_select.xml` (6620 B)
- extracted `Lastchaos Reborn/launcher.config.json` (811 B)
- extracted `Lastchaos Reborn/Data/Map.dta` (11048 B)

## Setting.ini (full, capped 6KB)
```
﻿; 클라이언트 해상도별 UI Gap
[GAP_800_600]
x=0
y=0
create=18
select=18
mindis=18
maxdis=20
minheight=3.4
maxheight=4

[GAP_1024_768]
x=0
y=0
create=18
select=19
mindis=18
maxdis=20
minheight=3.4
maxheight=4

[GAP_1152_864]
x=0
y=0
create=17
select=19
mindis=17
maxdis=20
minheight=3.4
maxheight=4

[GAP_1280_720]
x=0
y=0
create=17
select=21
mindis=17
maxdis=22
minheight=3.4
maxheight=4

[GAP_1280_800]
x=0
y=0
create=19
select=22
mindis=19
maxdis=22
minheight=3.4
maxheight=4

[GAP_1280_960]
x=0
y=0
create=17
select=19
mindis=17
maxdis=20
minheight=3.4
maxheight=4

[GAP_1280_1024]
x=0
y=0
create=17
select=18
mindis=17
maxdis=19
minheight=3.4
maxheight=4

[GAP_1440_900]
x=0
y=0
create=19
select=21
mindis=19
maxdis=22
minheight=3.4
maxheight=4

[GAP_1600_900]
x=0
y=0
create=19
select=21
mindis=19
maxdis=22
minheight=3.4
maxheight=4

[GAP_1600_1200]
x=0
y=0
create=17
select=19
mindis=17
maxdis=19
minheight=3.4
maxheight=4

[GAP_1680_1050]
x=0
y=0
create=20
select=21
mindis=20
maxdis=22
minheight=3.4
maxheight=4

[GAP_1920_1200]
x=0
y=0
create=20
select=21
mindis=20
maxdis=22
minheight=3.4
maxheight=4

[DROP_ITEM]
NORMAL_NAME=0xfff7f0FF
NORMAL_NAME_RARE=0xfffb40FF
NORMAL_NAME_ORIGIN=0xD338FFFF
NORMAL_BG=0xD0E0DF44
OVER_NAME=0xFFFFFFFF
OVER_NAME_RARE=0xFFD31DFF
OVER_NAME_ORIGIN=0x9900ccFF
OVER_BG=0x2EFF0A44

[SYSTEM_MSG]
NORMAL = 0xC4D6A6FF
ATTACK = 0x92C253FF
ATTACKED = 0xE2BE69FF
ERROR = 0xE28769FF
NOTIFY = 0x6060FFFF
USER = 0xC1FFEFFF

[CHAT_MSG]
NORMAL = 0xCCCCCCFF
PARTY = 0x91A7EAFF		
GUILD = 0xD6A6D6FF
TRADE = 0x50C800FF			
WHISPER = 0xE1B300FF				
SHOUT = 0xFF96BEFF
;SHOUT_THAI = 0xDF6900FF
NOTICE = 0xE18600FF
GM = 0xE18600FF
DUMMY = 0xFFFFFFFF				
LORD = 0xf6f82dFF
;LORD_GERMANY = 0x31CEC7FF
RANKER = 0x00EDBDFF				
RANKER_CONN = 0xFFFFFFFF			
NOTICE_SERVERDOWN = 0xFFFFFFFF
DUMMY2 = 0xFFFFFFFF
DUMMY3 = 0xFFFFFFFF
GMTOOL = 0xE18600FF			
PRESSCORPS = 0xFFFFFFFF			
EXPEDITION = 0x91A7EAFF			
NPCNOTICE = 0xFFFFFFFF			
CHANNEL_LEVEL = 0xF0B80FFF		
CHANNEL_TRADE = 0x35C235FF

[CHAT_NAME]
NORMAL = 0xFFFFFFFF			
PARTY = 0x5776E5FF				
GUILD = 0xBA54FFFF				
TRADE = 0x97FF93FF				
WHISPER	= 0xFFE97FFF			
SHOUT = 0xFFB27FFF
;SHOUT_THAI = 		
NOTICE = 0xFFFFFFFF
GM = 0xFFFFFFFF					
DUMMY = 0xFFFFFFFF				
LORD = 0xFFFFFFFF
;LORD_GAMIGO
RANKER = 0xFFFFFFFF				
RANKER_CONN = 0xFFFFFFFF			
NOTICE_SERVERDOWN = 0xFFFFFFFF
DUMMY2 = 0xFFFFFFFF
DUMMY3 = 0xFFFFFFFF	
GMTOOL = 0xFFFFFFFF				
PRESSCORPS = 0xFFFFFFFF			
EXPEDITION = 0x91A7EAFF	
NPCNOTICE = 0xFFFFFFFF			
CHANNEL_LEVEL = 0xE8EC46FF
CHANNEL_TRADE = 0x00A1FFFF

[CHAT_EXPEDITION_GROUP]
COL_0 = 0xFFFFFFFF
COL_1 = 0xFFFF3AFF
COL_2 = 0x00A170FF
COL_3 = 0xFFC000FF
		
```

## server_select.xml (full, capped 6KB)
```
﻿<?xml version="1.0" encoding="UTF-8"?>
<Window id="UIServerSelect" x="0" y="0" w="1600" h="900" hide="1" align_h="1" align_v="1" tooltip="-1"><UIBase id="server_select_panel" x="0" y="0" w="1600" h="900" hide="0" align_h="0" align_v="0" tooltip="-1"><UIImage id="img_background" x="548" y="228" w="503" h="445" hide="0" tex="intro_common.tex" align_h="0" align_v="0" tooltip="-1" l="0" t="281" r="503" b="726"><UIText id="text_title" x="130" y="20" w="240" h="14" hide="0" align_h="0" align_v="0" tooltip="-1" tooltip_width="0" str_idx="-1" str="" str_ellipsis="" color="0xf2c462ff" shadow="1" shadow_color="0xff" h_align="1" edge="-1"><back x="0" y="0" w="0" h="0" l="0" t="0" r="0" b="0" /></UIText><UIText id="text_desc" x="46" y="66" w="410" h="14" hide="0" align_h="0" align_v="0" tooltip="-1" tooltip_width="0" str_idx="-1" str="" str_ellipsis="" color="0xf2c462ff" shadow="1" shadow_color="0xff" h_align="1" edge="-1"><back x="0" y="0" w="0" h="0" l="0" t="0" r="0" b="0" /></UIText><UIText id="text_line1" x="46" y="106" w="410" h="14" hide="0" align_h="0" align_v="0" tooltip="-1" tooltip_width="0" str_idx="-1" str="" str_ellipsis="" color="0xe8e0ccff" shadow="1" shadow_color="0xff" h_align="1" edge="-1"><back x="0" y="0" w="0" h="0" l="0" t="0" r="0" b="0" /></UIText><UIText id="text_line2" x="46" y="128" w="410" h="14" hide="0" align_h="0" align_v="0" tooltip="-1" tooltip_width="0" str_idx="-1" str="" str_ellipsis="" color="0xf0d48cff" shadow="1" shadow_color="0xff" h_align="1" edge="-1"><back x="0" y="0" w="0" h="0" l="0" t="0" r="0" b="0" /></UIText><UIText id="text_head_server" x="46" y="175" w="180" h="14" hide="0" align_h="0" align_v="0" tooltip="-1" tooltip_width="0" str_idx="-1" str="" str_ellipsis="" color="0xf2c462ff" shadow="1" shadow_color="0xff" h_align="1" edge="-1"><back x="0" y="0" w="0" h="0" l="0" t="0" r="0" b="0" /></UIText><UIText id="text_head_room" x="232" y="175" w="150" h="14" hide="0" align_h="0" align_v="0" tooltip="-1" tooltip_width="0" str_idx="-1" str="" str_ellipsis="" color="0xf2c462ff" shadow="1" shadow_color="0xff" h_align="1" edge="-1"><back x="0" y="0" w="0" h="0" l="0" t="0" r="0" b="0" /></UIText><UIText id="text_head_state" x="385" y="175" w="74" h="14" hide="0" align_h="0" align_v="0" tooltip="-1" tooltip_width="0" str_idx="-1" str="" str_ellipsis="" color="0xf2c462ff" shadow="1" shadow_color="0xff" h_align="1" edge="-1"><back x="0" y="0" w="0" h="0" l="0" t="0" r="0" b="0" /></UIText><UIList id="list_server" x="42" y="197" w="188" h="160" hide="0" tex="intro_common.tex" align_h="0" align_v="0" tooltip="-1" itemx="0" itemy="0" itemshow_num="5" itemgap="1" item_count="5" pre_create="0"><select x="0" y="0" w="188" h="31" l="313" t="42" r="509" b="86" /><over x="0" y="0" w="188" h="31" l="315" t="64" r="506" b="86" /><UIListItem id="list_item_001" x="0" y="0" w="188" h="31" hide="0" align_h="0" align_v="0" tooltip="-1"><UIText id="text_name" x="16" y="8" w="100" h="14" hide="0" align_h="0" align_v="0" tooltip="-1" tooltip_width="0" str_idx="796" str="ฮาร์พ" str_ellipsis="" color="0xffffffff" shadow="1" shadow_color="0xff" h_align="0" edge="-1"><back x="0" y="0" w="0" h="0" l="0" t="0" r="0" b="0" /></UIText><UIImageArray id="img_server_state" x="118" y="8" w="63" h="15" hide="0" tex="intro_common.tex" align_h="0" align_v="0" tooltip="-1" render_idx="0"><surface0 x="0" y="0" w="63" h="15" l="505" t="652" r="568" b="667" desc="" /><surface1 x="0" y="0" w="63" h="15" l="569" t="652" r="632" b="667" desc="" /></UIImageArray></UIListItem><UIScrollBar x="0" y="0" w="188" h="158" hide="1" tex="intro_common.tex" align_h="0" align_v="0" tooltip="-1" vertical="1" right="1" scroll_pos="0" move_unit="5" item_count="0" item_per_page="5"><back x="0" y="0" w="0" h="0" l="0" t="0" r="0" b="0" /><button1 x="0" y="0" w="13" h="9" l0="402" t0="191" r0="413" b0="200" l1="415" t1="191" r1="426" b1="200" /><button2 x="0" y="0" w="13" h="9" l0="402" t0="232" r0="413" b0="241" l1="415" t1="232" r1="426" b1="241" /><thumb x="0" y="0" w="13" h="139" unit="9" l="415" t="200" r="426" b="232" /></UIScrollBar></UIList><UIList id="list_channel" x="232" y="197" w="213" h="160" hide="0" tex="intro_common.tex" align_h="0" align_v="0" tooltip="-1" itemx="0" itemy="0" itemshow_num="5" itemgap="1" item_count="5" pre_create="0"><select x="0" y="0" w="213" h="31" l="313" t="42" r="509" b="86" /><over x="0" y="0" w="213" h="31" l="315" t="64" r="506" b="86" /><UIListItem id="list_item_001" x="0" y="0" w="213" h="31" hide="0" align_h="0" align_v="0" tooltip="-1"><UIText id="text_name" x="8" y="8" w="150" h="14" hide="0" align_h="0" align_v="0" tooltip="-1" tooltip_width="0" str_idx="796" str="ฮาร์พ" str_ellipsis="" color="0xffffffff" shadow="1" shadow_color="0xff" h_align="0" edge="-1"><back x="0" y="0" w="0" h="0" l="0" t="0" r="0" b="0" /></UIText><UIText id="text_state" x="160" y="8" w="60" h="14" hide="0" align_h="0" align_v="0" tooltip="-1" tooltip_width="0" str_idx="371" str="ปกติ" str_ellipsis="" color="0x86ff67ff" shadow="1" shadow_color="0xff" h_align="1" edge="-1"><back x="0" y="0" w="0" h="0" l="0" t="0" r="0" b="0" /></UIText></UIListItem><UIScrollBar x="0" y="0" w="213" h="158" hide="1" tex="intro_common.tex" align_h="0" align_v="0" tooltip="-1" vertical="1" right="1" scroll_pos="0" move_unit="5" item_count="0" item_per_page="5"><back x="0" y="0" w="0" h="0" l="0" t="0" r="0" b="0" /><button1 x="0" y="0" w="13" h="9" l0="402" t0="191" r0="413" b0="200" l1="415" t1="191" r1="426" b1="200" /><button2 x="0" y="0" w="13" h="9" l0="402" t0="232" r0="413" b0="241" l1="415" t1="232" r1="426" b1="241" /><thumb x="0" y="0" w="13" h="139" unit="9" l="415" t="200" r="426" b="232" /></UIScrollBar></UIList><UIButton id="btn_ok" x="124" y="370" w="101" h="45" hide="0" tex="intro_common.tex" align_h="0" align_v="0" tooltip="-1" tooltip_width="0" str_idx="239" str="เริ่มเกม" newtype="0" edge="1" text_color="0xffff00ff"><uv type="0" l="313" t="92" r="414" b="137" /><uv type="1" l="418" t="92" r="519" 
```

## launcher.config.json (full, capped 6KB)
```
{
  "manifestUrl": "https://lastchaosreborn.com/patch/client/current/manifest.json",
  "signatureUrl": "https://lastchaosreborn.com/patch/client/current/manifest.sig",
  "installRoot": ".",
  "gameExecutable": "Bin/Nksp.exe",
  "gameArguments": "fkzktlfgod!",
  "crashReporterExecutable": "RebornCrashReporter.exe",
  "crashReporterStateRoot": "Lastchaos Reborn/CrashReports",
  "crashReporterLowDiskReserveBytes": 1073741824,
  "crashReporterIntakeUrl": "https://lastchaosreborn.com/api/crash-intake/v1/reports",
  "launcherManifestUrl": "https://lastchaosreborn.com/patch/launcher/current/launcher-release.json",
  "launcherSignatureUrl": "https://lastchaosreborn.com/patch/launcher/current/launcher-release.sig",
  "launcherUpdatePlanUrl": "https://lastchaosreborn.com/api/launcher-updates/v1/signed-plan"
}

```

## Map.dta (full, capped 6KB)
```
)                      ªª>           é   ä   D                 ÂC @,DhÓ?+     q   Ô                   B  D
×£?     ªB KD     ìC ÀOD     À¤D `©D	     §D àD    ÀD àD
    C  ¡DH           pD ð9D        °!D à;D!        °D À9D6        ©B KD7        °D BD9        @"D ðAD:        ÀªC  õCG        ÿC ¨bDI        à"D `>DK        pD `^DL        ð!D \DM        D  fDN        0D @BDY        D `6DZ        "D p=D[         D à9D\        °!D  LD]        @ìC àODm        `D ðHDn        "D IDo        D ÐMDp        D 0IDq        @ãC ÀXD{        ÀD  fD        D `nD        ÀC àC        @tD WD        PD ðID         D pID        PD ð8D°         D @`D²       üDöfD³       ÎDüiPDÀ        ÀáC h>Dâ         D 0BDç        PD NDý        ÀóC 0EDþ        `ðC H7Dÿ        ÀD \D      ü	DV`D       D JD       ÀýC pEDB       @ãCEDq      )ì¤D ©D}      ´D XD~       À D  cD       @÷C  _D       ðD `>D=       D PcD>       `D `eD?       àD °bD@        BC)Ô¬DA       @C Ø­DR        D  9DS      üDüa]Dk       @@D =Cp        "D à?D       D  7Dã       àOC ( Dä        ïB Då        wC Dæ       ÀñC PeDí       PýC¤YD^        üC @SD^       pD 09D^       	D  nD^       °"D  WDà        #D @`Dð       D Ð9Dñ        D fDT       0D `NDX      D¬MD                  ªª>          <     ¾                  h½D3³µB@d?   f  ¢  Þ                 ÀE  $Eº?(   H  È   Ï                      æD6ÍÛ>     9E à§D     ¨D  D    9D D     D  D
    ÆD  ÙD     àõD  uC      ³C 'E=          )4×D 8D7        (íD  ÿCI       )TÖD DK        ÝD ÀªCL         ÔD  ªCM         æD  ªCX       )úD Ð±CX        (ÉD Ð±CX        0ÉD À¸CX         âD @
DX       )ÜàD 0
DX        `ãD  ªCX         àD  ªCX       )úD  ¸CY        àöD @¯C[        (ëD 0D\        @îD D^        °9E à§D_        àõD ÀuCm        æD  ÿCn        HîD  Do        îD Dp        ØëD pDq        °ËD D{        ïD  ©C         ëD  D        @êD @D       áúÖDü D       ö ×DüC        XäD ðC        ¨ìD PD        @èDøCûC°        ØØD ×CË        ÎD  ÛCÌ        ÷D DÍ        `ÓD ÀvDÎ        `)E  ÷CÏ        pÑD Dý        ¨ÍD ÀpCÿ        @ðD  ÜC       ÆD ÀÙD_        D ô2E       àD ,(E       ¸C ¸&E       àD  ÉC       (áD àjC       hâD àjCÔ      h³C
'Eè        ãD  ÊC      ãD8CB      
¿ßD `qCC      áÊãD @qCD       D~ýDE       ðDáþDN      )ÝDlCO      ö@ßDlC^       °àD ÀD^        ÌD @±C^        ÷D À¸C^       @äD «Cð       ëD D                  ªª>           )   è   y                 3³ÅC33ÓAff¦?      B SD     D C      õC À¦D-           øD!ðwCI       ÔD `CK         D À]CL       øD!0VCM       øcD  ¹C[        àD  C\        @DßHCo        à%D Cq       ¼D!ðC{        (D ¸C        ð)D °C¡       ØõC¸¬C¢       ðäC ÀC£        @,D kC¤        XDðGÀC¥       ø£D C¦        ¨D!pCC§        hD!pLC¨       ø3*D ÐC©         ,D PC°       ¬D µC±         ªB SDÐ        D  CÑ       )¬D 8:DÛ       ×ãD×Dè       )ªD tDé       )Ì©D ÐDê       öD|wDë       ö0Dá*Dÿ       ú^DçÛPC        D  xB	       @D 8D
       ~D 7D       ÀD 7D       D  4D       @D  4Ds        õC À¦DF        D  CG        D  CH        }D 1DI        }D  =D^      4D `C^       púC P±C^      ´6DCð       D!p{C                 bX?¢  ß       ¥D ÀD    D @D    D  uD-           øD!ðwCI       ÔD `CK         D À]CL       øD!0VCM       øcD  ¹C[        àD  C\        @DßHCo        à%D Cq       ¼D!ðC{        (D ¸C        ð)D °C¡       ØõC¸¬C¢       ðäC ÀC£        @,D kC¤        XDðGÀC¥       ø£D C¦        ¨D!pCC§        hD!pLC¨       ø3*D ÐC©         ,D PC°       ¬D µC±         ªB SDÐ        D  CÑ       )¬D 8:DÛ       ×ãD×Dè       )ªD tDé       )Ì©D ÐDê       öD|wDë       ö0Dá*Dÿ       ú^DçÛPC        D  xB	       @D 8D
       ~D 7D       ÀD 7D       D  4D       @D  4Ds        õC À¦DF        D  CG        D  CH        }D 1DI        }D  =D^      4D `C^       púC P±C^      ´6DCð       D!p{C                  ªª>        Ä         d                   ¥D   A·ø?     C @wD      ³D  tB     AD  ÄB    D àD,          `³D  ÔB      )¬ºD  B       Ø´D @]B       0¶D ½B       ¸D tC       ¸D @aC      )l³D  vC       ³D  kB       PuD!p/C        D8¯C      ø#¢CáêD      øÃ CMD       ]D hD      ëC  ID/        hD àC/       nD  CC/       `~D  C/        bD  ¾C0       @>D À
D0       À+D @D0        +D ÀD0       ÀID  "D0       PD ÀD0       BD ÀD0       6D @D1        SD D1       @D  kD1      øC8D
O¡D2       !D @ZD2       ÿC @D2       @	D @!D2       àÞC ¨@D2       ÀD  6DQ       `C pwD{       AD  ÅB7       ð³D  òB9       `±D  BJ      µD àÂBK      M·D  ºBq       D ØD^       ÈµD úB^      )Ä¸D  C^      )´³Dð§=Cð      ¸D!eC                  ªª>        '       ð                  @`D  ðCØð@     @D  !D     ºC @dD   ú      
DDû      ×SzD"Dü       vD (Dý      )TD4!Dþ      áúDDI      ¨ºCüAdDL       ØD `DM       (D À'D^      Rh}D ¨D^       PpDD^       xnD ØD                   @Ì>                  ¾                 ÍL8C  XB\?     ÅC  KC 2   À        °C «C       p¸CðhC       0ºC ðC       ðÒC C       ÐÒC  C        ºC C        ÒC C       @âC àC	       0ºC  C
       °¨C ÇB        ¬C  ÎB       âC  »B       ðåC  ÈB       p¯C @ÇB       àÞC  ÈB      |âC!ðÍB       @sC ÀC       `C ÁC       @öC pÁC       ÐC ð¯C       ¢C  ÆC       îC pÆC      èÉC	D        ÂC	D        ôC À~C        
D  C       ÀáC  C        ÇC @¡B       ¬C  ?C       ðòC à²C       áC @ZC       áC @SC        ©C pC       0ôC 
```

## Nksp.exe
- version-like tokens (0): -
- ports seen: -
- keywords: REBORN, Reborn
- urls: -

## Engine.dll
- version-like tokens (3): 4096.0, 87983.62, 9654.2
- ports seen: 3000
- keywords: GameServer, Helper, LoginServer, Messenger, REBORN, Reborn, gamigo, helper, loginserver, reborn
- urls: http://127.0.0.1:, http://127.0.0.1:4311/webboard/freebbs/list, http://127.0.0.1:4311/webboard/freebbs/modify, http://127.0.0.1:4311/webboard/freebbs/view, http://127.0.0.1:4311/webboard/guildbbs/list, http://127.0.0.1:4311/webboard/guildbbs/modify, http://127.0.0.1:4311/webboard/guildbbs/view, http://127.0.0.1:4311/webboard/help/list, http://127.0.0.1:4311/webboard/help/view, http://127.0.0.1:4311/webboard/notice/list, http://127.0.0.1:4311/webboard/notice/view, http://lastchaos.gamigo.com/de/forum/, http://lastchaos.gamigo.com/es/forum/, http://lastchaos.gamigo.com/fr/forum/, http://lastchaos.gamigo.com/it/forum/

## GameMP.dll
- version-like tokens (0): -
- ports seen: -
- keywords: Helper, Messenger, Reborn
- urls: http://www.croteam.com/mods/TheSecondEncounter

## EntitiesMP.dll
- version-like tokens (0): -
- ports seen: -
- keywords: REBORN, Reborn, reborn
- urls: -

## Our june-2015 server side
- LC_VER assignments: not found

## version-related lines in OUR server source
- LoginServer/IPCheck.cpp: 	{1210115000UL,1210115079UL},
- LoginServer/IPCheck.cpp: 	{3231499520UL,3231500031UL},
- GameServer/Battle.cpp: 						penalty = -15000;
- GameServer/doFuncEvent.cpp: ft = gserver->m_itemProtoList.CreateItem(itemidx, -1, 0, 0, 150000);
- GameServer/CmdMsg.cpp: 						<< (int) 150000
- ShareLib/MessageType.h: 	MSG_CHANGE_150000_EXP,					    // ê²½íì¹ 150,000

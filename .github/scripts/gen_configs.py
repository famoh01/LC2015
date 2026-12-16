#!/usr/bin/env python3
"""Write per-service newStobm.bin configs (+ log4cxx configs) into a run tree.

Usage: gen_configs.py <runroot>
<runroot> must contain the flat binaries (Helper, Messenger, ...).
Layout matches GetServerPath()=cwd on UNIX: each service runs from its own
subdirectory, so configs live at <runroot>/<service>/newStobm.bin and
GameServer reads <runroot>/GameServer/data/newStobm.bin.
"""
import os
import sys

DB_IP = "127.0.0.1"
DB_USER = "lc"
DB_PASS = "lc"

DB_CHAR = "newproject_db"
DB_DATA = "newproject_data"
DB_AUTH = "newproject_db_auth"
DB_CATALOG = "newproject_catalog"

# engine-consistent ports (from client Engine.dll probe)
P_HELPER = 3000
P_LOGIN = 4001
P_CONNECTOR = 4006
P_GAME_CH1 = 4101
P_GAME_CH2 = 4113
P_GAME_CH3 = 4114
P_MESSENGER = 4112
P_SUBHELPER = 50401
P_MESSENGER_GM = 4115
P_MESSENGER_SUB = 4116

def db_section(name, dbname):
    return (
        f"[{name}]\n"
        f"IP={DB_IP}\n"
        f"DBName={dbname}\n"
        f"User={DB_USER}\n"
        f"Password={DB_PASS}\n"
    )

def gs_body(subno: int, port: int) -> str:
    return (

        "[Server]\n"
        "Number=1\n"
        f"SubNumber={subno}\n"
        f"IP={DB_IP}\n"
        f"Port={port}\n"
        "AllowExternalIP=TRUE\n"
        "\n" + db_section("Char DB", DB_CHAR) + "\n"
        + db_section("Data DB", DB_DATA) + "\n"
        + db_section("Catalog DB", DB_CATALOG) + "\n"
        + db_section("Auth DB", DB_AUTH) + "\n"
        "[Messenger Server]\n"
        f"IP={DB_IP}\n"
        f"Port={P_MESSENGER}\n"
        "\n"
        "[Connector Server]\n"
        f"IP={DB_IP}\n"
        f"Port={P_CONNECTOR}\n"
        "\n"
        "[Helper Server]\n"
        f"IP={DB_IP}\n"
        f"Port={P_HELPER}\n"
        "\n"
        "[SubHelper Server]\n"
        f"IP={DB_IP}\n"
        f"Port={P_SUBHELPER}\n"
        "\n"
        "[Block IP]\n"
        "Number=0\n"
        "\n"
        "[Block Band]\n"
        "Number=0\n"
        "\n"
        "[Zones]\n"
        "Count=7\n"
        "\n"
        "[Zone_0]\n"
        "No=1\n"
        "Remote=TRUE\n"
        "Remote_IP=127.0.0.1\n"
        f"Remote_Port={port}\n"
        "\n"
        "[Zone_1]\n"
        "No=4\n"
        "Remote=FALSE\n"
        "\n"
        "[Zone_2]\n"
        "No=7\n"
        "Remote=FALSE\n"
        "\n"
        "[Zone_3]\n"
        "No=22\n"
        "Remote=TRUE\n"
        "Remote_IP=127.0.0.1\n"
        f"Remote_Port={port}\n"
        "\n"
        "[Zone_4]\n"
        "No=38\n"
        "Remote=FALSE\n"
        "\n"
        "[Zone_5]\n"
        "No=25\n"
        "Remote=FALSE\n"
        "\n"
        "[Zone_6]\n"
        "No=0\n"
        "Remote=FALSE\n"
        "\n"
        "[GMTOOL]\n"
        "count=0\n"
    )

CONFIGS = {
    "Helper/newStobm.bin": (
        "[Server]\n"
        "Number=1\n"
        f"IP={DB_IP}\n"
        f"Port={P_HELPER}\n"
        "\n" + db_section("Char DB", DB_CHAR)
    ),
    "Messenger/newStobm.bin": (
        "[Server]\n"
        f"IP={DB_IP}\n"
        f"Port={P_MESSENGER}\n"
        f"GMPort={P_MESSENGER_GM}\n"
        f"SubHelperPort={P_MESSENGER_SUB}\n"
    ),
    "SubHelper/newStobm.bin": (
        "[Server]\n"
        "Number=1\n"
        f"IP={DB_IP}\n"
        f"Port={P_SUBHELPER}\n"
        "\n"
        "[Messenger Server]\n"
        f"IP={DB_IP}\n"
        f"Port={P_MESSENGER_SUB}\n"
        "\n" + db_section("Char DB", DB_CHAR) + "\n"
        + db_section("Data DB", DB_DATA)
    ),
    "Connector/newStobm.bin": (
        "[Server]\n"
        "Number=1\n"
        "MaxSubServer=3\n"
        f"IP={DB_IP}\n"
        f"Port={P_CONNECTOR}\n"
        "\n" + db_section("User DB", DB_AUTH) + "\n"
        + db_section("Auth DB", DB_AUTH) + "\n"
        + db_section("Event DB", DB_AUTH) + "\n"
        "[Billing Server]\n"
        f"IP={DB_IP}\n"
        "Port=1\n"
    ),
    "LoginServer/newStobm.bin": (
        "[Server]\n"
        "No=1\n"
        f"IP={DB_IP}\n"
        f"Port={P_LOGIN}\n"
        "AllowExternalIP=TRUE\n"
        "\n"
        "[GM ID]\n"
        "egbs=1\n"
        "\n" + db_section("User DB", DB_CHAR) + "\n"
        + db_section("Data DB", DB_DATA) + "\n"
        + db_section("Auth DB", DB_AUTH) + "\n"
        "[Messenger Server]\n"
        f"IP={DB_IP}\n"
        f"Port={P_MESSENGER}\n"
        "\n"
        "[Connector Server]\n"
        "Count=1\n"
        "\n"
        "[Connector_0]\n"
        "Number=1\n"
        "MaxSubNumber=3\n"
        f"IP={DB_IP}\n"
        f"Port={P_CONNECTOR}\n"
        "\n"
        "[Block IP]\n"
        "Number=0\n"
        "\n"
        "[Block Band]\n"
        "Number=0\n"
    ),
    "GameServer/data/newStobm.bin": gs_body(1, P_GAME_CH1),
    "GameServer2/data/newStobm.bin": gs_body(2, P_GAME_CH2),
    "GameServer3/data/newStobm.bin": gs_body(3, P_GAME_CH3),
}

LOG4CXX = """<?xml version="1.0"?>
<log4j:configuration xmlns:log4j="http://jakarta.apache.org/log4j/">
  <appender name="console" class="org.apache.log4j.ConsoleAppender">
    <layout class="org.apache.log4j.PatternLayout">
      <param name="ConversionPattern" value="%p %c - %m%n"/>
    </layout>
  </appender>
  <root>
    <priority value="debug"/>
    <appender-ref ref="console"/>
  </root>
</log4j:configuration>
"""

def main():
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    root = sys.argv[1]
    for rel, body in CONFIGS.items():
        path = os.path.join(root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", errors="replace") as f:
            f.write(body)
        print("wrote", path)
    # GameServer binary data stubs for ch1/ch2/ch3 (all-zero counts = valid empty dataset)
    for gs_name in ("GameServer", "GameServer2", "GameServer3"):
        gs_data = os.path.join(root, gs_name, "data")
        os.makedirs(gs_data, exist_ok=True)
        # local zone attr/height maps: CMapAttr::Load requires files of exactly 2*w*h bytes (w=h=100 -> 20000)
        for zf in ("z0.attr", "z0.height", "z4.attr", "z4.height", "z7.attr", "z7.height", "z38.attr", "z38.height", "z25.attr", "z25.height"):
            with open(os.path.join(gs_data, zf), "wb") as fh:
                fh.write(b"\x00" * 20000)
        with open(os.path.join(gs_data, "customtitle.bin"), "wb") as f:
            f.write(b"\x00" * 16)  # nOptionCount, nFrontCount, nBackCount, nEffectCount = 0
        print("wrote", os.path.join(gs_data, "customtitle.bin"))

    # log configs: root + each service dir (LoginServer wants ../log.xml)
    log_targets = [root] + [os.path.dirname(os.path.join(root, k)) for k in CONFIGS]
    for d in dict.fromkeys(log_targets):
        for name in ("log4cxx.xml", "log.xml", "log4cxx.properties"):
            # properties variant: minimal console config
            path = os.path.join(d, name)
            if name.endswith(".properties"):
                body = (
                    "log4j.rootLogger=DEBUG, A1\n"
                    "log4j.appender.A1=org.apache.log4j.ConsoleAppender\n"
                    "log4j.appender.A1.layout=org.apache.log4j.PatternLayout\n"
                    "log4j.appender.A1.layout.ConversionPattern=%p %c - %m%n\n"
                )
            else:
                body = LOG4CXX
            with open(path, "w", encoding="utf-8") as f:
                f.write(body)
        print("wrote logs in", d)
    return 0

if __name__ == "__main__":
    sys.exit(main())

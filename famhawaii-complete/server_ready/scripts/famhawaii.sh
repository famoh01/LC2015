#!/usr/bin/env bash
# Fam Hawaii server control:  scripts/famhawaii.sh start|stop|restart|status|logs
# Start order is the original StartServers.bat order (Messenger, Helper, SubHelper, Connector,
# Login, GameServer). Each program runs in its own directory exactly like the Windows release.
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
RUN="$ROOT/run"; mkdir -p "$RUN" "$ROOT/LogFiles"
# จำนวนห้อง (แชนแนล) อ่านจาก FH_CHANNELS ใน config/famhawaii.env (ค่าเริ่มต้น 4)
NCH=$(awk -F= '$1=="FH_CHANNELS"{gsub(/[^0-9]/,"",$2);print $2}' "$ROOT/config/famhawaii.env" 2>/dev/null); NCH=${NCH:-4}
CH=""; for ((k=2;k<=NCH;k++)); do CH="$CH GameServer_ch$k:GameServer"; done
ORDER="Messenger:Messenger Helper:Helper SubHelper:SubHelper Billing:fh_billing.py Connector:Connector Login:LoginServer GameServer:GameServer$CH"

pid_alive() { [ -f "$RUN/$1.pid" ] && kill -0 "$(cat "$RUN/$1.pid")" 2>/dev/null; }

wait_port() { # name port seconds
  local i
  for ((i=0;i<$3;i++)); do
    if ss -ltn 2>/dev/null | awk '{print $4}' | grep -qE "[:.]$2\$"; then return 0; fi
    pid_alive "$1" || return 1
    sleep 1
  done
  return 1
}

port_of() {
  local cfg="$ROOT/$1/newStobm.bin"; [[ "$1" == GameServer* ]] && cfg="$ROOT/$1/data/newStobm.bin"
  awk -F= '/^\[Server\]/{s=1;next} /^\[/{s=0} s&&$1=="Port"{print $2; exit}' "$cfg"
}

start() {
  ulimit -n 65535 2>/dev/null || true
  if ! pid_alive GameServer; then
    python3 "$ROOT/scripts/configure.py" | tail -n 2 || exit 1     # refresh IP (FH_PUBLIC_IP=auto) + configs
    bash "$ROOT/scripts/fix_expiry.sh" || echo "  (expiry fix skipped)"
  fi
  for item in $ORDER; do
    dir=${item%%:*}; bin=${item##*:}
    if pid_alive "$dir"; then echo "  $dir already running"; continue; fi
    [ -f "$ROOT/$dir/newStobm.bin" ] || [ -f "$ROOT/$dir/data/newStobm.bin" ] || { echo "Missing config for $dir - run scripts/configure.sh"; exit 1; }
    ( cd "$ROOT/$dir" && exec nohup "./$bin" > "$ROOT/LogFiles/${dir}.console.log" 2>&1 ) &
    echo $! > "$RUN/$dir.pid"
    port=$(port_of "$dir"); limit=20; [[ "$dir" == GameServer* ]] && limit=600
    printf "  %-10s pid %-7s port %-6s " "$dir" "$(cat "$RUN/$dir.pid")" "$port"
    if wait_port "$dir" "$port" "$limit"; then echo "OK"; else
      echo "FAILED"; echo "----- last lines of LogFiles/${dir}.console.log -----"; tail -n 25 "$ROOT/LogFiles/${dir}.console.log"; exit 1; fi
  done
  echo "Fam Hawaii is running."
}

stop() {
  for item in $(echo $ORDER | tr ' ' '\n' | tac); do
    dir=${item%%:*}
    if pid_alive "$dir"; then
      kill -TERM "$(cat "$RUN/$dir.pid")" 2>/dev/null
      for _ in $(seq 1 30); do pid_alive "$dir" || break; sleep 1; done
      pid_alive "$dir" && kill -KILL "$(cat "$RUN/$dir.pid")" 2>/dev/null
      echo "  stopped $dir"
    fi
    rm -f "$RUN/$dir.pid"
  done
}

status() {
  for item in $ORDER; do dir=${item%%:*}
    if pid_alive "$dir"; then s="running (pid $(cat "$RUN/$dir.pid"), port $(port_of "$dir"))"; else s="stopped"; fi
    printf "  %-10s %s\n" "$dir" "$s"; done
}

case "${1:-}" in
  start) start ;; stop) stop ;; restart) stop; start ;; status) status; echo; bash "$ROOT/scripts/online.sh" ;;
  online) bash "$ROOT/scripts/online.sh" "${2:-}" ;;
  logs) tail -n 50 -f "$ROOT"/LogFiles/*.log ;;
  *) echo "usage: $0 start|stop|restart|status|online|logs"; exit 2 ;;
esac

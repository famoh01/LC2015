#!/usr/bin/env bash
# Fam Hawaii - create the 4 databases from the existing November-2018 dumps, install the Thai
# account table, create a dedicated DB user and write its password into config/famhawaii.env.
# Safe to re-run ONLY on a fresh install: it DROPS and recreates the four databases.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ENV="$ROOT/config/famhawaii.env"
[ -f "$ENV" ] || cp "$ROOT/config/famhawaii.env.example" "$ENV"
# shellcheck disable=SC1090
set -a; . "$ENV"; set +a
ADMIN=${FH_DB_ADMIN:-"sudo mariadb"}

if [ "${1:-}" != "--yes" ]; then
  echo "This will DROP and recreate: $FH_DB_DATA $FH_DB_CHAR $FH_DB_AUTH $FH_DB_POST"
  read -r -p "Type YES to continue: " ok; [ "$ok" = "YES" ] || exit 1
fi

# The source uses mixed-case table names (t_cashItemdate, t_magicLevel ...). The original dump
# notes this; MariaDB must run with lower_case_table_names=1 (set before the data dir is created).
lctn=$($ADMIN -N -e "SELECT @@lower_case_table_names")
initc=$($ADMIN -N -e "SELECT @@init_connect")
case "$initc" in *tis620*) ;; *) echo "WARNING: init_connect is not 'SET NAMES tis620' - Thai text from the database will be garbled. Install conf/60-famhawaii.cnf (see README_TH.md).";; esac
if [ "$lctn" != "1" ]; then
  echo "ERROR: MariaDB lower_case_table_names=$lctn, must be 1."
  echo "See README_TH.md section 'MariaDB' (scripts/install_deps.sh does this on a fresh install)."
  exit 1
fi

if [ -z "${FH_DB_PASSWORD:-}" ]; then
  FH_DB_PASSWORD=$(head -c 32 /dev/urandom | base64 | tr -dc 'A-Za-z0-9' | head -c 24)
  sed -i "s/^FH_DB_PASSWORD=.*/FH_DB_PASSWORD=$FH_DB_PASSWORD/" "$ENV"
  chmod 600 "$ENV"
  echo "Generated DB password and saved it in config/famhawaii.env"
fi

load() { # db file
  echo "  importing $(basename "$2") -> $1"
  # The dumps are UTF-8 with backslash escapes.
  { echo "SET NAMES utf8mb4; SET SESSION sql_mode='NO_ENGINE_SUBSTITUTION';"; xz -dc "$2"; } | $ADMIN --default-character-set=utf8mb4 "$1"
}

$ADMIN <<SQL
DROP DATABASE IF EXISTS \`$FH_DB_DATA\`; CREATE DATABASE \`$FH_DB_DATA\` DEFAULT CHARACTER SET utf8mb3;
DROP DATABASE IF EXISTS \`$FH_DB_CHAR\`; CREATE DATABASE \`$FH_DB_CHAR\` DEFAULT CHARACTER SET utf8mb3;
DROP DATABASE IF EXISTS \`$FH_DB_AUTH\`; CREATE DATABASE \`$FH_DB_AUTH\` DEFAULT CHARACTER SET utf8mb3;
DROP DATABASE IF EXISTS \`$FH_DB_POST\`; CREATE DATABASE \`$FH_DB_POST\` DEFAULT CHARACTER SET utf8mb3;
SQL
load "$FH_DB_DATA" "$ROOT/sql/01_data.sql.xz"
load "$FH_DB_CHAR" "$ROOT/sql/02_db.sql.xz"
load "$FH_DB_AUTH" "$ROOT/sql/03_db_auth.sql.xz"
load "$FH_DB_POST" "$ROOT/sql/04_post.sql.xz"
echo "  installing Thai account table"
$ADMIN "$FH_DB_AUTH" < "$ROOT/sql/10_famhawaii_thai_auth.sql"

$ADMIN <<SQL
CREATE USER IF NOT EXISTS '$FH_DB_USER'@'127.0.0.1' IDENTIFIED BY '$FH_DB_PASSWORD';
CREATE USER IF NOT EXISTS '$FH_DB_USER'@'localhost' IDENTIFIED BY '$FH_DB_PASSWORD';
ALTER USER '$FH_DB_USER'@'127.0.0.1' IDENTIFIED BY '$FH_DB_PASSWORD';
ALTER USER '$FH_DB_USER'@'localhost' IDENTIFIED BY '$FH_DB_PASSWORD';
GRANT SELECT,INSERT,UPDATE,DELETE,CREATE,DROP,INDEX,ALTER,CREATE TEMPORARY TABLES,LOCK TABLES,EXECUTE
  ON \`$FH_DB_DATA\`.* TO '$FH_DB_USER'@'127.0.0.1', '$FH_DB_USER'@'localhost';
GRANT SELECT,INSERT,UPDATE,DELETE,CREATE,DROP,INDEX,ALTER,CREATE TEMPORARY TABLES,LOCK TABLES,EXECUTE
  ON \`$FH_DB_CHAR\`.* TO '$FH_DB_USER'@'127.0.0.1', '$FH_DB_USER'@'localhost';
GRANT SELECT,INSERT,UPDATE,DELETE,CREATE,DROP,INDEX,ALTER,CREATE TEMPORARY TABLES,LOCK TABLES,EXECUTE
  ON \`$FH_DB_AUTH\`.* TO '$FH_DB_USER'@'127.0.0.1', '$FH_DB_USER'@'localhost';
GRANT SELECT,INSERT,UPDATE,DELETE,CREATE,DROP,INDEX,ALTER,CREATE TEMPORARY TABLES,LOCK TABLES,EXECUTE
  ON \`$FH_DB_POST\`.* TO '$FH_DB_USER'@'127.0.0.1', '$FH_DB_USER'@'localhost';
FLUSH PRIVILEGES;
SQL
echo "Databases ready. Next: scripts/configure.sh, then scripts/create_account.sh <id> <password>"

#!/usr/bin/env bash
# Create a Fam Hawaii player account:  scripts/create_account.sh <id> <password> [identity-code]
#   id:        3-20 chars, letters/digits/underscore
#   password:  4-32 chars, letters/digits and  _ - . ! @ # $ % ^ & * + =  (no quotes/backslash)
#   identity:  optional 7-13 digit code (default 0000000). The Thai game asks for it when a
#              character is deleted (CHARDEL_CHECKID) and its last 7 digits to reset a stash password.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
set -a; . "$ROOT/config/famhawaii.env"; set +a
ADMIN=${FH_DB_ADMIN:-"sudo mariadb"}
id=${1:-}; pw=${2:-}; cid=${3:-0000000}
[[ "$id" =~ ^[A-Za-z0-9_]{3,20}$ ]] || { echo "invalid id"; exit 1; }
[[ "$pw" =~ ^[A-Za-z0-9_.!@#$%^\&*+=-]{4,32}$ ]] || { echo "invalid password"; exit 1; }
[[ "$cid" =~ ^[0-9]{7,13}$ ]] || { echo "identity code must be 7-13 digits"; exit 1; }
$ADMIN "$FH_DB_AUTH" -e "INSERT INTO bg_user (a_idname,a_passwd,a_gametype,a_specialsw,a_special,a_stash_password,a_cid) VALUES ('$id','$pw','LC',0,0,'$cid','$cid')"
echo "Account '$id' created."

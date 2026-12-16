#!/usr/bin/env bash
# Write every newStobm.bin from config/famhawaii.env
exec python3 "$(cd "$(dirname "$0")" && pwd)/configure.py" "$@"

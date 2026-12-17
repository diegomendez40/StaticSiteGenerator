#!/bin/sh
set -eu
cd "$(dirname "$0")"
python_bin="${PYTHON:-python3}"
"$python_bin" src/main.py
exec "$python_bin" -m http.server 8888 --bind 127.0.0.1 --directory public

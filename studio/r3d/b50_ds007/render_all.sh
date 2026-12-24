#!/bin/bash
# background render with resume (skips saved frames)
S=$(cd "$(dirname "$0")" && pwd); cd ${TC:-/home/claude/bk}; mkdir -p fr; [ -f start.txt ] || date > start.txt
until [ $(ls fr | grep -c '^f_') -ge 2400 ]; do python3 "$S/scene.py" 0 2399 fr 6 2>&1 | grep -E "^[0-9]+ [0-9.]+$|Error|Traceback" >> log_render.txt; done
date > done.txt

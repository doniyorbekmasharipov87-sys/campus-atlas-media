#!/bin/bash
# background render with resume (skips saved frames)
S=$(cd "$(dirname "$0")" && pwd); cd ${TC:-/home/claude/gv}; mkdir -p fr; [ -f start.txt ] || date > start.txt
until [ $(ls fr | grep -c '^f_') -ge 1314 ]; do python3 "$S/scene.py" 0 1313 fr 6 >> log_render.txt 2>&1; done
date > done.txt

#!/bin/bash
# background render with resume (skips saved frames)
S=$(cd "$(dirname "$0")" && pwd); cd ${TC:-/home/claude/tc}; mkdir -p fr; [ -f start.txt ] || date > start.txt
until [ $(ls fr | grep -c '^f_') -ge 1356 ]; do python3 "$S/scene.py" 0 1355 fr 6 >> log_render.txt 2>&1; done
date > done.txt

#!/bin/bash
# background render with resume (skips saved frames)
S=$(cd "$(dirname "$0")" && pwd); cd ${TC:-/home/claude/bk}; mkdir -p fr; [ -f start.txt ] || date > start.txt
until [ $(ls fr | grep -c '^f_') -ge 1464 ]; do python3 "$S/scene.py" 0 1463 fr 6 720x1280 >> log_render.txt 2>&1; done
date > done.txt

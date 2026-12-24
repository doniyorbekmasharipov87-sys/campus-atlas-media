#!/bin/bash
# background render with resume (skips saved frames); 2688 frames. Needs $TC/photo.png first (scene.py photo + photo.py).
S=$(cd "$(dirname "$0")" && pwd); cd ${TC:-/home/claude/sh}; mkdir -p fr; [ -f start.txt ] || date > start.txt
until [ $(ls fr | grep -c '^f_') -ge 2688 ]; do python3 "$S/scene.py" ${F0:-0} ${F1:-2687} fr 6 2>&1 | grep -E "^[0-9]+ [0-9.]+$|Error|Traceback" >> log_render.txt; [ -n "$F1" ] && break; done
date > done.txt

#!/bin/bash
# background render with resume (skips saved frames); 2340 frames, 540x960, 6 spp + OIDN
S=$(cd "$(dirname "$0")" && pwd); cd ${TC:-/home/claude/cf}; mkdir -p fr; [ -f start.txt ] || date > start.txt
until [ $(ls fr | grep -c '^f_') -ge 2340 ]; do python3 "$S/scene.py" ${F0:-0} ${F1:-2339} fr 6 2>&1 | grep -E "^[0-9]+ [0-9.]+$|Error|Traceback" >> log_render.txt; [ -n "$F1" ] && break; done
date > done.txt

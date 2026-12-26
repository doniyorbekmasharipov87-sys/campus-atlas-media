#!/bin/bash
# resumable background render: frames F0..F1 (default all 2664) at 540x960, 6 spp + OIDN -> $TC/fr/f_####.jpg
S=$(cd "$(dirname "$0")" && pwd); cd ${TC:-/home/claude/ic}; mkdir -p fr; [ -f start.txt ] || date > start.txt
F0=${F0:-0}; F1=${F1:-2663}; N=$((F1-F0+1))
until [ $(ls fr | grep -c '^f_') -ge $N ]; do python3 "$S/scene.py" $F0 $F1 fr 6 2>&1 | grep -E "^[0-9]+ [0-9.]+$|Error|Traceback" >> log_render.txt; done
date > done.txt

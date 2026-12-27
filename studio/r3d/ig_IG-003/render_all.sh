#!/bin/bash
# resumable background render: frames F0..F1 (default all 2550) NATIVE 1080x1920, 3 spp (8 in the 1/250 s photo) + OIDN -> $TC/fr/f_####.png
S=$(cd "$(dirname "$0")" && pwd); cd ${TC:-/home/claude/ic3}; mkdir -p fr; [ -f start.txt ] || date > start.txt
F0=${F0:-0}; F1=${F1:-2549}; N=$((F1-F0+1))
cnt() { local c=0; for f in $(seq $F0 $F1); do [ -f fr/f_$(printf %04d $f).png ] && c=$((c+1)); done; echo $c; }
until [ $(cnt) -ge $N ]; do python3 "$S/scene.py" $F0 $F1 fr 3 1080x1920 2>&1 | grep -E "^[0-9]+ [0-9.]+$|Error|Traceback" >> log_render.txt; done
date > done.txt

#!/bin/bash
# resumable background render: frames F0..F1 (default all 2460) at 540x960, 6 spp + OIDN -> $TC/fr/f_####.jpg
S=$(cd "$(dirname "$0")" && pwd); cd ${TC:-/home/claude/ic2}; mkdir -p fr; [ -f start.txt ] || date > start.txt
F0=${F0:-0}; F1=${F1:-2459}; N=$((F1-F0+1))
cnt() { local c=0; for f in $(seq $F0 $F1); do [ -f fr/f_$(printf %04d $f).jpg ] && c=$((c+1)); done; echo $c; }
until [ $(cnt) -ge $N ]; do python3 "$S/scene.py" $F0 $F1 fr 6 2>&1 | grep -E "^[0-9]+ [0-9.]+$|Error|Traceback" >> log_render.txt; done
date > done.txt

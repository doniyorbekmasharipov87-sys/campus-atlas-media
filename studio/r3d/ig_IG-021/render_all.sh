#!/bin/bash
# resumable background render: frames F0..F1 (default all) NATIVE 1080x1920, 1 spp (front views) / 2 spp (cutaway side views) + OIDN (albedo+normal), filter glossy 1.0 -> $TC/fr/f_####.png
S=$(cd "$(dirname "$0")" && pwd); cd ${TC:-/home/claude/ic21}; mkdir -p fr; [ -f start.txt ] || date > start.txt
NF=$(cd $S && python3 -c "from motion import NF; print(NF)")
F0=${F0:-0}; F1=${F1:-$((NF-1))}; N=$((F1-F0+1))
cnt() { local c=0; for f in $(seq $F0 $F1); do [ -f fr/f_$(printf %04d $f).png ] && c=$((c+1)); done; echo $c; }
until [ $(cnt) -ge $N ]; do python3 "$S/scene.py" $F0 $F1 fr 2 1080x1920 2>&1 | grep -E "^[0-9]+ [0-9.]+$|Error|Traceback" >> log_render.txt; done
date > done.txt

#!/bin/bash
# resumable background render: frames F0..F1 (default all) NATIVE 1080x1920, 1 spp + OIDN -> $TC/fr/f_####.png
# Blender restarted every 40 frames, each chunk under a 15-min timeout (a long single process hung once at frame 348).
S=$(cd "$(dirname "$0")" && pwd); cd ${TC:-/home/claude/ic29}; mkdir -p fr; [ -f start.txt ] || date > start.txt
NF=$(cd $S && python3 -c "from motion import NF; print(NF)")
F0=${F0:-0}; F1=${F1:-$((NF-1))}
for pass in 1 2 3; do
  for a in $(seq $F0 40 $F1); do b=$((a+39)); [ $b -gt $F1 ] && b=$F1
    miss=0; for f in $(seq $a $b); do [ -f fr/f_$(printf %04d $f).png ] || { miss=1; break; }; done
    [ $miss = 0 ] && continue
    timeout 900 python3 "$S/scene.py" $a $b fr 1 1080x1920 > chunk.log 2>&1; grep -E "^[0-9]+ [0-9.]+$|Error|Traceback" chunk.log >> log_render.txt
  done
done
date > done.txt

#!/bin/bash
# resumable background render: frames F0..F1 (default all) NATIVE 1080x1920, 1 spp + OIDN -> $TC/fr/f_####.png
# a fresh Blender process every 40 frames (a long-running process got ~40 % slower: 12-13 s vs 8.5 s per frame)
S=$(cd "$(dirname "$0")" && pwd); cd ${TC:-/home/claude/ic23}; mkdir -p fr; [ -f start.txt ] || date > start.txt
NF=$(cd $S && python3 -c "from motion import NF; print(NF)")
F0=${F0:-0}; F1=${F1:-$((NF-1))}
for ((a=F0; a<=F1; a+=40)); do b=$((a+39)); [ $b -gt $F1 ] && b=$F1
  for k in 1 2 3; do
    miss=0; for f in $(seq $a $b); do [ -f fr/f_$(printf %04d $f).png ] || { miss=1; break; }; done
    [ $miss = 0 ] && break
    python3 "$S/scene.py" $a $b fr 1 1080x1920 >> log_render.txt 2>&1
  done
done
date > done.txt

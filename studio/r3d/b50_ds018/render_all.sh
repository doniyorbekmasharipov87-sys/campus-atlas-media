#!/bin/bash
# background render with resume (skips saved frames); 2496 frames, 540x960, 6 spp + OIDN
S=$(cd "$(dirname "$0")" && pwd); cd ${TC:-/home/claude/fh}; mkdir -p fr; [ -f start.txt ] || date > start.txt
until [ $(ls fr | grep -c '^f_.*png$') -ge 2496 ]; do python3 "$S/scene.py" 0 2495 fr 6 >> log_render.txt 2>&1; done
date > done.txt

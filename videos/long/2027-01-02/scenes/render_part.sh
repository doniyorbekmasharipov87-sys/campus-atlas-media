#!/bin/bash
# usage: render_part.sh F0 F1  — resumable; frames to /home/claude/work/fr02 (960x540, 6 spp + OIDN)
cd "$(dirname "$0")"; mkdir -p /home/claude/work/fr02
N=$(( $2 - $1 + 1 ))
until [ $(ls /home/claude/work/fr02 | awk -v a=$1 -v b=$2 -F'[_.]' '$2>=a && $2<=b' | wc -l) -ge $N ]; do
  python3 heatpump.py render $1 $2 /home/claude/work/fr02 6 2>&1 | grep --line-buffered -E "^frame|Error|Traceback" >> /home/claude/work/render02.log
done
echo DONE $1 $2 >> /home/claude/work/render02.log

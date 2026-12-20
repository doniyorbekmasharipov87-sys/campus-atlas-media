#!/bin/bash
# usage: render_part.sh F0 F1  — resumable; frames to /home/claude/work/fr
cd /home/claude/campus-atlas-media/videos/long/2026-12-24/scenes
N=$(( $2 - $1 + 1 ))
until [ $(ls /home/claude/work/fr | awk -v a=$1 -v b=$2 -F'[_.]' '$2>=a && $2<=b' | wc -l) -ge $N ]; do
  python3 shaft.py render $1 $2 /home/claude/work/fr 6 2>&1 | grep -E "^frame|Error|Traceback" >> /home/claude/work/render.log
done
echo DONE $1 $2 >> /home/claude/work/render.log

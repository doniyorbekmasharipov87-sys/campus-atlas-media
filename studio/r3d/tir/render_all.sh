#!/bin/bash
cd /home/claude/tir
until [ $(ls fr 2>/dev/null | wc -l) -ge 2004 ]; do
  python3 /home/claude/campus-atlas-media/studio/r3d/tir/scene.py 0 2003 fr 6 >> log_render.txt 2>&1
done
echo ALLDONE > done.txt

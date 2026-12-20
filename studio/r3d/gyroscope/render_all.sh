#!/bin/bash
# background chunked render with resume (skips existing frames)
cd /home/claude/gy
until [ $(ls fr 2>/dev/null | wc -l) -ge 2016 ]; do
  python3 /home/claude/campus-atlas-media/studio/r3d/gyroscope/scene.py 0 2015 fr 6 >> log_render.txt 2>&1
done
echo ALLDONE > done.txt

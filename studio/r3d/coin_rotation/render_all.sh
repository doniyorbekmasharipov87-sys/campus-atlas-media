cd /home/claude/campus-atlas-media/studio/r3d/coin_rotation
until [ $(ls /home/claude/w/fr 2>/dev/null | wc -l) -ge 1800 ]; do python3 scene.py 0 1799 /home/claude/w/fr 6 > /home/claude/w/render.log 2>&1; done

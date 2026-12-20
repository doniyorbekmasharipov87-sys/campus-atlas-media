#!/bin/bash
cd /home/claude/ca60
for job in "press 0 1403" "gears 0 953" "impact 0 1241"; do
  set -- $job
  until [ $(ls fr/$1 2>/dev/null | wc -l) -ge $(( $3 - $2 + 1 )) ]; do
    python3 scenes.py $1 $2 $3 fr/$1 6 >> log_$1.txt 2>&1
  done
done
echo ALLDONE > done.txt

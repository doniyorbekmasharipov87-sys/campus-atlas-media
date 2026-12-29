#!/bin/bash
# one Edge voice file + word timings per line of voice.txt (retries when the service drops the connection)
S=$(cd "$(dirname "$0")" && pwd); D=${VD:-/home/claude/campus-atlas-media/studio/r3d/ig_IG-021/voice}; i=0
while IFS= read -r l; do mkdir -p $D/v$i
  if [ "$(cat $D/v$i/t.txt 2>/dev/null)" != "$l" ] || [ ! -s $D/v$i/w.json ]; then echo "$l" > $D/v$i/t.txt; rm -f $D/v$i/w.json
    for k in 1 2 3 4 5 6; do timeout 50 python3 "$S/../../edge_words.py" $D/v$i/t.txt $D/v$i en-US-AndrewNeural +12% >/dev/null 2>&1; [ -s $D/v$i/w.json ] && break; sleep 4; done; fi
  python3 -c "import json;w=json.load(open('$D/v$i/w.json'))['words'];print($i,round(w[-1]['end'],2),[(x['text'],round(x['start'],2)) for x in w])"; i=$((i+1)); done < "$S/voice.txt"

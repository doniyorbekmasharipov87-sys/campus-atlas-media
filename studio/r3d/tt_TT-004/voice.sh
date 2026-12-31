#!/bin/bash
# one Edge voice file + word timings per line of voice.txt — uz-UZ-MadinaNeural, rate +0 % (owner approved 30.12 ~16:45)
S=$(cd "$(dirname "$0")" && pwd); D=$S/voice; i=0
while IFS= read -r l; do mkdir -p $D/v$i
  if [ "$(cat $D/v$i/t.txt 2>/dev/null)" != "$l" ] || [ ! -s $D/v$i/w.json ]; then echo "$l" > $D/v$i/t.txt; rm -f $D/v$i/w.json
    for k in 1 2 3 4 5 6; do timeout 50 python3 "$S/../../edge_words.py" $D/v$i/t.txt $D/v$i uz-UZ-MadinaNeural +0% >/dev/null 2>&1; [ -s $D/v$i/w.json ] && break; sleep 4; done; fi
  python3 -c "import json;w=json.load(open('$D/v$i/w.json'))['words'];print($i,round(w[-1]['end'],2),' '.join(x['text']+'@'+str(round(x['start'],2)) for x in w))"; i=$((i+1)); done < "$S/voice.txt"

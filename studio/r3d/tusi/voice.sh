#!/bin/bash
# one Edge voice file + word timings per line of voice.txt
S=$(cd "$(dirname "$0")" && pwd); D=${TC:-/home/claude/tc}; i=0
while IFS= read -r l; do mkdir -p $D/v$i; echo "$l" > $D/v$i/t.txt; python3 "$S/../../edge_words.py" $D/v$i/t.txt $D/v$i en-US-AndrewNeural +12%; ffprobe -v error -show_entries format=duration -of csv=p=0 $D/v$i/voice.mp3; python3 -c "import json;w=json.load(open('$D/v$i/w.json'))['words'];print($i,w[-1]['end'],[(x['text'],round(x['start'],2)) for x in w])"; i=$((i+1)); done < "$S/voice.txt"

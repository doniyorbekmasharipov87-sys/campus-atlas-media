#!/bin/bash
# encode every finished 600-frame block of raw Cycles frames ($TC/fr, NATIVE 1080x1920 PNG) to parts/raw_pN.mp4 (CRF 14, lossless-looking) and commit,
# so a later run can resume: ffmpeg -i parts/raw_pN.mp4 -start_number N*600 $TC/fr/f_%04d.png restores the frames.
S=$(cd "$(dirname "$0")" && pwd); D=${TC:-/home/claude/ic19}; mkdir -p $S/parts
NF=$(cd $S && python3 -c "from motion import NF; print(NF)"); L=$((NF-1)); for p in 0 1 2 3 4; do a=$((p*600)); b=$((a+599)); [ $b -gt $L ] && b=$L
  [ -f $S/parts/raw_p$p.mp4 ] && continue
  ok=1; for f in $(seq $a $b); do [ -f $D/fr/f_$(printf %04d $f).png ] || { ok=0; break; }; done
  [ $ok = 1 ] || continue
  ffmpeg -y -loglevel error -framerate 60 -start_number $a -i $D/fr/f_%04d.png -frames:v $((b-a+1)) -c:v libx264 -preset slow -crf 15 -pix_fmt yuv420p $S/parts/raw_p$p.mp4 && echo "part $p ($a-$b) encoded"
done

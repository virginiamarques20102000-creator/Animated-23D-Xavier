#!/bin/bash
# Post-process each part as soon as its render is done (film.py --only-part, 60 fps), then join everything.
cd "$(dirname "$0")/.."
LOG=${LOGDIR:-/tmp}
SL="mc30_p1 mc30_p2 mc30_p3 mc30_p4 mc30_p5 mc30_p6 mc30_p7"
OUT=videos/mc30_p7/out/30_dias_no_minecraft.mp4
k=0
for s in $SL; do
  until grep -q "^$s done" "$LOG/queue.log" 2>/dev/null; do sleep 60; done
  if [ ! -f "videos/$s/out/film_part_60.mp4" ]; then
    nice -n 5 python3 tools/film.py $OUT $SL --only-part $k --fps 60 > "$LOG/film_$s.log" 2>&1
  fi
  echo "$s film done" >> "$LOG/film.log"
  k=$((k+1))
done
python3 tools/film.py $OUT $SL --reuse --fps 60 > "$LOG/film_all.log" 2>&1
echo "film all done" >> "$LOG/film.log"

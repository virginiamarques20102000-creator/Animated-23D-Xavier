#!/bin/bash
# Render several parts in parallel on the CPU (resumable). usage: tools/render_queue.sh WORKERS slug1 slug2 ...
cd "$(dirname "$0")/.."
N=$1; shift
LOG=${LOGDIR:-/tmp}
run() { find "videos/$1/frames" -type f -size -1k -delete 2>/dev/null; RBX_FAST=1 RBX_TURBO=1 RBX_JPEG=1 python3 tools/blend.py "$1" final all 1 100 > "$LOG/$1_final.log" 2>&1; echo "$1 done" >> "$LOG/queue.log"; }
for s in "$@"; do
  while [ "$(jobs -rp | wc -l)" -ge "$N" ]; do sleep 10; done
  run "$s" &
done
wait
echo "all done" >> "$LOG/queue.log"

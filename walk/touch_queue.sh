#!/bin/bash
# touch-only school: 3 variants x 3 seeds, run for $1 seconds then stopped (resumes from runs/ttouch_*_last.pt next time)
cd "$(dirname "$0")"
for v in shared untied shuffled; do for s in 1 2 3; do
  [ -f results/ttouch_${v}_${s}.json ] || SEED=$s VAR=$v THREADS=1 OMP_NUM_THREADS=1 timeout ${1:-560} /home/user/venv/bin/python tenttouch.py train >> results/logs/ttouch_${v}_${s}.log 2>&1 &
done; done; wait
for f in results/logs/ttouch_*.log; do echo "$(basename $f .log) $(grep -E '^ep|^test' $f | tail -1 | cut -c1-120)"; done

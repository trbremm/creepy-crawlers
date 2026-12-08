#!/bin/bash
# 24 runs of loopmem.py, 4 at a time (cloud container, 4 cores). GMIN=0: trained waits 0..40 (pilots: travel is not learned without short waits).
cd "$(dirname "$0")"
for s in 1 2 3; do for a in "hold none" "hold one" "travel none" "travel one" "hold coarse" "hold ruler" "hold random" "travel ruler"; do set -- $a; echo "$1 $2 $s"; done; done |
  xargs -P 4 -L 1 bash -c 'GMIN=0 MODE=$0 SEAMS=$1 SEED=$2 python loopmem.py > results/logs/loopmem_$0_$1_s$2.log 2>&1'

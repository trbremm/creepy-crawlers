#!/bin/bash
# 18 spiral runs, 4 at a time
cd "$(dirname "$0")"; mkdir -p results/logs
for s in 1 2 3; do for p in same moire moire8; do for l in 1 0; do echo "$p $l $s"; done; done; done | \
  xargs -P 4 -n 3 sh -c 'PITCH=$0 LOOP=$1 AXIS=0 SEED=$2 python spiral.py > results/logs/spiral_$0_L$1_A0_s$2.log 2>&1'

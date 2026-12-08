#!/bin/bash
# 12 wave runs, 4 at a time
cd "$(dirname "$0")"; mkdir -p results/logs
for s in 1 2 3; do for l in 1 0; do for a in 1 0; do echo "$l $a $s"; done; done; done | \
  xargs -P 4 -n 3 sh -c 'LOOP=$0 AXIS=$1 SEED=$2 python wave.py > results/logs/wave_L$0_A$1_s$2.log 2>&1'

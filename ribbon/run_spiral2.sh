#!/bin/bash
# 12 spiral2 runs, 2 at a time; waits for the modadd runs
cd "$(dirname "$0")"; mkdir -p results/logs
while pgrep -f run_modadd.sh > /dev/null; do sleep 20; done
for s in 1 2 3; do for p in moire same; do for e in closed open; do echo "$p $e $s"; done; done; done | \
  xargs -P 2 -n 3 sh -c 'PITCH=$0 ENDS=$1 D=4 AXIS=0 SEED=$2 python spiral2.py > results/logs/spiral2_$0_$1_D4_A0_s$2.log 2>&1'

#!/bin/bash
# 18 modadd runs, 2 at a time
cd "$(dirname "$0")"; mkdir -p results/logs
for s in 1 2 3; do for g in cyl_loop cyl_open torus; do for a in 1 0; do echo "$g $a $s"; done; done; done | \
  xargs -P 2 -n 3 sh -c 'GEO=$0 D=1 AXIS=$1 SEED=$2 python modadd.py > results/logs/modadd_$0_D1_A$1_s$2.log 2>&1'

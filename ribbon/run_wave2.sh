#!/bin/bash
# 24 wave2 runs, 4 at a time
cd "$(dirname "$0")"; mkdir -p results/logs
{ for s in 1 2 3; do for g in cyl_loop cyl_open torus; do for a in 0 1; do echo "$g 4 $a $s"; done; done; done
  for s in 1 2 3; do for a in 0 1; do echo "torus 1 $a $s"; done; done; } | \
  xargs -P 4 -n 4 sh -c 'GEO=$0 D=$1 AXIS=$2 SEED=$3 python wave2.py > results/logs/wave2_$0_D$1_A$2_s$3.log 2>&1'

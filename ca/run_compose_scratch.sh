#!/bin/bash
# Scratch baseline for compose.py: one 32-point volume trained on each composed task, 2,500 steps; P at a time.
cd "$(dirname "$0")"; P=${P:-6}; L=results/logs; mkdir -p $L
job(){ n=$(echo "$*" | tr ' ' '_'); SSTEPS=2500 python compose.py "$@" > $L/cmp_$n.log 2>&1; }; export -f job; export L
{ for t in T1 T2; do for s in 1 2 3; do echo scratch $t own $s; done; done; } | xargs -P $P -I{} bash -c 'job {}'

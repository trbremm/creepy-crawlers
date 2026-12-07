#!/bin/bash
# Seamless composition (compose.py): all runs, 4 at a time. Logs in results/logs/cmp_*.log, lines in results/compose_runs.jsonl
cd "$(dirname "$0")"; P=${P:-4}; L=results/logs; mkdir -p $L
job(){ n=$(echo "$*" | tr ' ' '_'); python compose.py "$@" > $L/cmp_$n.log 2>&1; }; export -f job; export L
{ echo curve; for s in 1 2 3; do for k in life count fromcount; do echo school $k own $s; done; done; } | xargs -P $P -I{} bash -c 'job {}'
{ for s in 1 2 3; do for k in life count fromcount; do echo school $k shared $s; done; done; } | xargs -P $P -I{} bash -c 'job {}'
{ for m in own shared; do for t in T1 T2; do for s in 1 2 3; do echo compose $t $m $s; done; done; done; for t in T1 T2; do for s in 1 2 3; do echo scratch $t shared $s; done; done; } | xargs -P $P -I{} bash -c 'job {}'

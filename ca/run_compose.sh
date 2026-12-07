#!/bin/bash
# Seamless composition (compose.py), round 3: shared curve first, then own curve; 4 at a time.
# Logs in results/logs/cmp_*.log, lines in results/compose_runs.jsonl. Scratch volumes: run_compose_scratch.sh (run separately).
cd "$(dirname "$0")"; P=${P:-4}; L=results/logs; mkdir -p $L
job(){ n=$(echo "$*" | tr ' ' '_'); python compose.py "$@" > $L/cmp_$n.log 2>&1; }; export -f job; export L
q(){ xargs -P $P -I{} bash -c 'job {}'; }
{ echo curve; for s in 1 2 3; do echo school life own $s; done; } | q
{ for s in 1 2 3; do for k in life count fromcount; do echo school $k shared $s; done; done; for s in 1 2 3; do for k in count fromcount; do echo school $k own $s; done; done; } | q
{ for m in shared own; do for t in T1 T2; do for s in 1 2 3; do echo compose $t $m $s; done; done; done; } | q
{ for t in T1 T2; do for s in 1 2 3; do echo scratch $t own $s; done; done; } | SSTEPS=2500 q

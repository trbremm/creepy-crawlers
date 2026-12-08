#!/bin/bash
# All composition runs (round 3 + standard port), resumable: a job whose log already holds its JSON line is skipped. 4 at a time.
cd "$(dirname "$0")"; P=${P:-4}; L=results/logs; mkdir -p $L
job(){ n=$(echo "$*" | tr ' ' '_'); grep -q '^{"cmd"' $L/cmp_$n.log 2>/dev/null && return; python compose.py "$@" > $L/cmp_$n.log 2>&1; }; export -f job; export L
q(){ xargs -P $P -I{} bash -c 'job {}'; }
{ echo curve; for s in 1 2 3; do echo school life own $s; done; } | q
{ echo portref life; for s in 1 2 3; do for k in life count fromcount; do echo school $k shared $s; done; done; for s in 1 2 3; do for k in count fromcount; do echo school $k own $s; done; done; } | q
{ echo portref count; for t in T1 T2; do for s in 1 2 3; do echo compose $t shared $s; done; done; } | q
{ for s in 1 2 3; do for k in life count fromcount; do echo school $k std $s; done; done; } | q
{ for m in std own; do for t in T1 T2; do for s in 1 2 3; do echo compose $t $m $s; done; done; done; } | q
{ for t in T1 T2; do for s in 1 2 3; do echo scratch $t own $s; done; done; } | SSTEPS=2500 q

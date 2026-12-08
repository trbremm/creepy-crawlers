#!/bin/bash
# TRACK arm (parts trained so their resting state follows a late or changing input): 9 schools then 6 compositions, shared curve,
# settles scored at 16 and 24 (TS=16,24). Resumable like run_compose_all.sh. P at a time.
cd "$(dirname "$0")"; P=${P:-6}; L=results/logs; mkdir -p $L; export TS=16,24
job(){ n=$(echo "$*" | tr ' ' '_'); grep -q '^{"cmd"' $L/cmp_$n.log 2>/dev/null && return; python compose.py "$@" > $L/cmp_$n.log 2>&1; }; export -f job; export L
q(){ xargs -P $P -I{} bash -c 'job {}'; }
{ for s in 1 2 3; do for k in life count fromcount; do echo school $k track $s; done; done; } | q
{ for t in T1 T2; do for s in 1 2 3; do echo compose $t track $s; done; done; } | q

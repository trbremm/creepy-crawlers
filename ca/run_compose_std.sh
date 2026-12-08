#!/bin/bash
# Standard port (third option): learn the two standard slices once (portref life, then portref count), then 9 schools with the
# frozen slices at their ends (mode std, shared curve), then the 6 compositions. 4 at a time. Needs runs/cmp_curve.pt.
cd "$(dirname "$0")"; P=${P:-4}; L=results/logs; mkdir -p $L
job(){ n=$(echo "$*" | tr ' ' '_'); python compose.py "$@" > $L/cmp_$n.log 2>&1; }; export -f job; export L
q(){ xargs -P $P -I{} bash -c 'job {}'; }
job portref life; job portref count
{ for s in 1 2 3; do for k in life count fromcount; do echo school $k std $s; done; done; } | q
{ for t in T1 T2; do for s in 1 2 3; do echo compose $t std $s; done; done; } | q

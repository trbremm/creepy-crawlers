#!/bin/bash
# GAP arm: parts trained to follow a late/changing input (as track) AND kept out of each other's reach: sockets 2.4 apart (ZV=2.4), free
# points >= 0.95 from both socket planes (GAP=0.95), so two joined parts touch only through the socket. 9 schools then 6 compositions.
cd "$(dirname "$0")"; P=${P:-6}; L=results/logs; mkdir -p $L; export TS=16,24 ZV=2.4 GAP=0.95
job(){ n=$(echo "$*" | tr ' ' '_'); grep -q '^{"cmd"' $L/cmp_$n.log 2>/dev/null && return; python compose.py "$@" > $L/cmp_$n.log 2>&1; }; export -f job; export L
q(){ xargs -P $P -I{} bash -c 'job {}'; }
{ for s in 1 2 3; do for k in life count fromcount; do echo school $k gap $s; done; done; } | q
{ for t in T1 T2; do for s in 1 2 3; do echo compose $t gap $s; done; done; } | q

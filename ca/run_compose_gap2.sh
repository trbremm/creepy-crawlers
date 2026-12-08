#!/bin/bash
# GAP2 arm (2026-12-08): as gap, but the clearance is uneven: free points >= 0.5 above the input socket (they still hear the board)
# and >= 1.35 below the output socket, so two joined parts are >= 1.85 apart (reach 1.8) and touch only through the socket.
cd "$(dirname "$0")"; P=${P:-6}; L=results/logs; mkdir -p $L; export TS=16,24 ZV=2.4 GAPB=0.5 GAPT=1.35
job(){ n=$(echo "$*" | tr ' ' '_'); grep -q '^{"cmd"' $L/cmp_$n.log 2>/dev/null && return; python compose.py "$@" > $L/cmp_$n.log 2>&1; }; export -f job; export L
q(){ xargs -P $P -I{} bash -c 'job {}'; }
{ for s in 1 2 3; do for k in life count fromcount; do echo school $k gap2 $s; done; done; } | q
{ for t in T1 T2; do for s in 1 2 3; do echo compose $t gap2 $s; done; done; } | q

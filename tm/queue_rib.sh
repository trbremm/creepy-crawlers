#!/bin/bash
# v2: train the tape and head ribbons (3 seeds each), then join every tape with every head, then long runs for matched pairs
cd "$(dirname "$0")"
{ for s in 1 2 3; do for p in tape head; do echo "V2=1 TAG=_v2 PART=$p SEED=$s python tmrib.py > logs/tmrib_${p}_s${s}_v2.log 2>&1"; done; done; } | xargs -P 4 -I{} bash -c "{}"
{ for t in 1 2 3; do for h in 1 2 3; do echo "TAG=_v2 JOIN=1 TS=$t HS=$h python tmrib.py > logs/tmrib_join_t${t}_h${h}_v2.log 2>&1"; done; done
  for s in 1 2 3; do echo "TAG=_v2 JOIN=1 LONG=1 TS=$s HS=$s python tmrib.py > logs/tmrib_join_t${s}_h${s}_v2_long.log 2>&1"; done; } | xargs -P 4 -I{} bash -c "{}"

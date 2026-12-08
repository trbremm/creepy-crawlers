#!/bin/bash
# v3 parts: every tape with every head (short tests + noise), then long runs for pairs of the good tapes with each head
cd "$(dirname "$0")"
while [ ! -f runs/tmrib_head_s2_v3.pt ] || [ ! -f runs/tmrib_head_s3_v3.pt ]; do sleep 15; done
{ for t in 1 3 2; do for h in 1 2 3; do echo "TAG=_v3 JOIN=1 TS=$t HS=$h python tmrib.py > logs/tmrib_join_t${t}_h${h}_v3.log 2>&1"; done; done
  for t in 1 3; do echo "TAG=_v3 JOIN=1 LONG=1 TS=$t HS=1 python tmrib.py > logs/tmrib_join_t${t}_h1_v3_long.log 2>&1"; done; } | xargs -P 4 -I{} bash -c "{}"

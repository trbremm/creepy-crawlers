#!/bin/bash
# job queue for the TM runs: 4 at a time
cd "$(dirname "$0")"
{
for s in 2 3; do echo "ARM=c SEED=$s python tm.py > logs/tm_c_s$s.log 2>&1"; done
for a in a b; do for s in 1 2 3; do echo "SWEEP=1 ARM=$a SEED=$s python tm.py > logs/sweep_${a}_s$s.log 2>&1"; done; done
for a in a b; do for s in 1 2 3; do [ "$a$s" = a1 ] || echo "EVAL=1 ARM=$a SEED=$s python tm.py > logs/eval_${a}_s$s.log 2>&1"; done; done
} | xargs -P 3 -I{} bash -c "{}"

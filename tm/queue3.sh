#!/bin/bash
# third queue (replaces the tail of queue2): last eval, then halt lights for every machine
cd "$(dirname "$0")"
{
echo "EVAL=1 ARM=c SEED=3 python tm.py > logs/eval_c_s3.log 2>&1"
for a in b c a; do for s in 1 2 3; do echo "for t in 1 2 3; do ARM=$a SEED=$s TREE_SEED=\$t python halt.py; ARM=$a SEED=$s TREE_SEED=\$t SIGMA=0.1 python halt.py; done > logs/halt_${a}_s$s.log 2>&1"; done; done
} | xargs -P 3 -I{} bash -c "{}"

#!/bin/bash
# second queue: arm c sweeps and evals, halt lights for every machine (clean, and with neuron noise 0.1)
cd "$(dirname "$0")"
# (started alongside the first queue)
{
for s in 1 2 3; do echo "SWEEP=1 ARM=c SEED=$s python tm.py > logs/sweep_c_s$s.log 2>&1"; echo "EVAL=1 ARM=c SEED=$s python tm.py > logs/eval_c_s$s.log 2>&1"; done
for a in a b c; do for s in 1 2 3; do echo "for t in 1 2 3; do ARM=$a SEED=$s TREE_SEED=\$t python halt.py; ARM=$a SEED=$s TREE_SEED=\$t SIGMA=0.1 python halt.py; done > logs/halt_${a}_s$s.log 2>&1"; done; done
} | xargs -P 2 -I{} bash -c "{}"

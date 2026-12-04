#!/bin/bash
# (replaced 2026-12-04 22:05: owner chose body-then-aiming in this slot; the clapping test is in clap_test.sh)
cd "$(dirname "$0")"
for s in 1 2 3; do ( OMP_NUM_THREADS=1 SKILL=body SEED=$s GENS=150 /home/user/venv/bin/python tentbody.py > results/logs/tbody_body_$s.log 2>&1 && \
  OMP_NUM_THREADS=1 SKILL=aim SEED=$s GENS=100 /home/user/venv/bin/python tentbody.py > results/logs/tbody_aim_$s.log 2>&1 ) & done; wait

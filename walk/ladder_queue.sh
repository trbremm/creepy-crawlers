#!/bin/bash
# owner 2026-12-04: ladder stage 1 first, then the clapping test; both wait for the grab schools to finish
cd "$(dirname "$0")"
while pgrep -f "school_chain.sh" > /dev/null || [ $(pgrep -fc "python tentskill.py") -gt 0 ]; do sleep 60; done
for s in 1 2 3; do
  OMP_NUM_THREADS=1 SEED=$s GENS=100 /home/user/venv/bin/python tentlad.py > results/logs/tlad_notice_${s}.log 2>&1 &
  NOHAB=1 OMP_NUM_THREADS=1 SEED=$s GENS=100 /home/user/venv/bin/python tentlad.py > results/logs/tlad_notice_${s}_nohab.log 2>&1 &
done; wait
exec ./clap_queue.sh

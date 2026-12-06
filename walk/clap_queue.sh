#!/bin/bash
# (replaced 2026-12-04 22:05: owner chose body-then-aiming in this slot; the clapping test is in clap_test.sh)
# body cells with 12 and (owner 22:25: if stuck near 0.2 rad, suspect capacity) 20 hidden units, run side by side
cd "$(dirname "$0")"
for h in 12 20; do for s in 1 2 3; do sfx=$([ $h = 12 ] || echo _h$h)
 ( H=$h OMP_NUM_THREADS=1 SKILL=body SEED=$s GENS=300 /home/user/venv/bin/python tentbody.py > results/logs/tbody_body_$s$sfx.log 2>&1 && \
   H=$h OMP_NUM_THREADS=1 SKILL=aim SEED=$s GENS=100 /home/user/venv/bin/python tentbody.py > results/logs/tbody_aim_$s$sfx.log 2>&1 ) & done; done
# control arm (owner 22:37): the single cell, no body school, on the spread-out targets, same budget (400 generations), eye at the base
for s in 1 2 3; do RADIAL=1 EYE=1 H=12 MUSC=1 OMP_NUM_THREADS=1 K=3 SKILL=reach SEED=$s GENS=400 TAG=_scratch /home/user/venv/bin/python tentskill.py > results/logs/tskill_reach_${s}_musc_eye_radial_scratch.log 2>&1 & done; wait

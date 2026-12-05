#!/bin/bash
# 2026-12-05: fair rerun of body-then-aim vs single cell on the MOTOR arm (MUSC=0), commands widened to curl 1.2 / lean 1.2.
# Why motors: with muscles even a hand controller cannot reach the 0.4 / 0.8 m bins (61 / 32 cm at MUSCTH 1.2); with motors it reaches 80 / 67 % within 10 cm.
cd "$(dirname "$0")"
export MUSC=0 CURLMAX=1.2 LEANMAX=1.2 OMP_NUM_THREADS=1 TAGB=_motor
for h in 12 20; do for s in 1 2 3; do sfx=$([ $h = 12 ] || echo _h$h)
 ( H=$h SKILL=body SEED=$s GENS=300 /home/user/venv/bin/python tentbody.py > results/logs/tbody_body_$s${sfx}_motor.log 2>&1 && \
   H=$h SKILL=aim SEED=$s GENS=100 /home/user/venv/bin/python tentbody.py > results/logs/tbody_aim_$s${sfx}_motor.log 2>&1 ) & done; done
for s in 1 2 3; do RADIAL=1 EYE=1 H=12 K=3 SKILL=reach SEED=$s GENS=400 TAG=_scratch_motor /home/user/venv/bin/python tentskill.py > results/logs/tskill_reach_${s}_eye_radial_scratch_motor.log 2>&1 & done; wait

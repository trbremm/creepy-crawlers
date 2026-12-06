#!/bin/bash
# 2026-12-05 (owner "Yes" to the coordinator's plan): body-then-aim vs single cell on the REDESIGNED muscles (set point 2.4, strength 3.0),
# 3 s per reach, relative nerve (tip minus target only), practised distances 0.55-1.3 m (0.35/0.45 and 1.45/1.55 m held out).
# Motor arm (today's motors) as a reference with the same task. Names end _m24 / _motor3s.
cd "$(dirname "$0")"
export TPER=3 NREL=1 RMIN=0.55 RMAX=1.3 RBINS=0.35,0.45,0.8,1.2,1.45,1.55 CURLMAX=1.2 LEANMAX=1.2 OMP_NUM_THREADS=1
PY=/home/user/venv/bin/python
for h in 12 20; do for s in 1 2 3; do sfx=$([ $h = 12 ] || echo _h$h)
 ( MUSC=1 MUSCTH=2.4 MUSCG=3.0 TAGB=_m24 H=$h SKILL=body SEED=$s GENS=300 $PY tentbody.py > results/logs/tbody_body_$s${sfx}_m24.log 2>&1 && \
   MUSC=1 MUSCTH=2.4 MUSCG=3.0 TAGB=_m24 H=$h SKILL=aim SEED=$s GENS=100 $PY tentbody.py > results/logs/tbody_aim_$s${sfx}_m24.log 2>&1 ) & done; done
for s in 1 2 3; do
 ( MUSC=0 TAGB=_motor3s H=12 SKILL=body SEED=$s GENS=300 $PY tentbody.py > results/logs/tbody_body_${s}_motor3s.log 2>&1 && \
   MUSC=0 TAGB=_motor3s H=12 SKILL=aim SEED=$s GENS=100 $PY tentbody.py > results/logs/tbody_aim_${s}_motor3s.log 2>&1 ) &
 MUSC=1 MUSCTH=2.4 MUSCG=3.0 RADIAL=1 EYE=1 H=12 K=3 SKILL=reach SEED=$s GENS=400 TAG=_scratch_m24 $PY tentskill.py > results/logs/tskill_reach_${s}_m24_scratch.log 2>&1 &
done; wait

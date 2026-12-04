#!/bin/bash
cd "$(dirname "$0")"
while pgrep -f "school_chain.sh" > /dev/null || pgrep -f "SKILL=s4" > /dev/null || [ $(pgrep -fc "python tentskill.py") -gt 0 ]; do sleep 60; done
for s in 1 2 3; do
  MUSC=1 OMP_NUM_THREADS=1 K=3 SKILL=grab SEED=$s GENS=120 INIT=runs/tskill_reach_${s}_musc.npz TAG=_fromreach /home/user/venv/bin/python tentskill.py > results/logs/tskill_grab_${s}_musc_fromreach.log 2>&1 &
  CLAP=1 MUSC=1 OMP_NUM_THREADS=1 K=3 SKILL=grab SEED=$s GENS=120 INIT=runs/tskill_reach_${s}_musc.npz TAG=_fromreach /home/user/venv/bin/python tentskill.py > results/logs/tskill_grab_${s}_musc_clap_fromreach.log 2>&1 &
  CLAP=1 THERMO=1 MUSC=1 OMP_NUM_THREADS=1 K=3 SKILL=grab SEED=$s GENS=120 INIT=runs/tskill_reach_${s}_musc.npz TAG=_fromreach /home/user/venv/bin/python tentskill.py > results/logs/tskill_grab_${s}_musc_clap_thermo_fromreach.log 2>&1 &
done; wait

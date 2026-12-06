#!/bin/bash
# grab schools in sequence for one seed: land -> s2 (land+wrap) -> s3 (+alift) -> s4 (+grab), each from the previous cell
cd "$(dirname "$0")"; s=$1; G=${G:-60}; prev=runs/tskill_reach_${s}_musc.npz
for sk in land s2 s3 s4; do
  MUSC=1 OMP_NUM_THREADS=1 K=3 SKILL=$sk SEED=$s GENS=$G INIT=$prev TAG=_school /home/user/venv/bin/python tentskill.py >> results/logs/tskill_${sk}_${s}_musc_school.log 2>&1
  prev=runs/tskill_${sk}_${s}_musc_school.npz; [ -f $prev ] || exit 1
done

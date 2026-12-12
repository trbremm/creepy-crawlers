#!/bin/bash
cd /home/user/creepy-crawlers
export VEYE=med=gmed_still_s1,front=hand ESUF=_clean SUF=_clean
s=$1
JOB=forward SEED=$s python -B vision/efference.py > vision/results/eff_fwd_clean_s$s.log 2>&1
JOB=inverse SEED=$s FSEED=$s python -B vision/efference.py > vision/results/eff_inv_clean_s$s.log 2>&1
if [ "$s" = 1 ]; then JOB=hand python -B vision/steady.py > vision/results/steady_hand_clean.log 2>&1; fi
JOB=school SEED=$s python -B vision/steady.py > vision/results/steady_school_clean_s$s.log 2>&1
while [ ! -f vision/results/steady_hand_clean.json ]; do sleep 20; done
JOB=test SEED=$s python -B vision/steady.py > vision/results/steady_test_clean_s$s.log 2>&1


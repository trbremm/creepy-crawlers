#!/bin/bash
# loopstep: waits for loopx runs to finish, then 27 runs, 4 at a time. Seeds 4-6 were never looked at while tuning.
cd "$(dirname "$0")"
while pgrep -f "python loopx.py" > /dev/null; do sleep 20; done
L=()
for s in 1 2 3 4 5 6; do for t in add mvplace mvrate; do L+=("tied $t $s"); done; done
for s in 1 2 3; do for t in add mvplace mvrate; do L+=("plain $t $s"); done; done
printf '%s\n' "${L[@]}" | K=4 STEPS=5000 PW=3 xargs -P 4 -L 1 bash -c 'python loopstep.py $0 $1 $2 > logs/loopstep_$1_$0_$2.log 2>&1'

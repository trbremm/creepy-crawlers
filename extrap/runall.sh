#!/bin/bash
# 27 runs, 4 at a time, longest first
cd "$(dirname "$0")"
jobs_list=()
for s in 1 2 3; do for t in mvplace mvrate add; do for m in coarse; do jobs_list+=("$m $t $s"); done; done; done
for s in 1 2 3; do for t in mvplace mvrate add; do for m in tied plain; do jobs_list+=("$m $t $s"); done; done; done
printf '%s\n' "${jobs_list[@]}" | xargs -P 4 -L 1 bash -c 'python loopx.py $0 $1 $2 > logs/loopx_$1_$0_$2.log 2>&1'

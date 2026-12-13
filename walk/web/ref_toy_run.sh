#!/bin/sh
# The reference bug in the critters toy at 1x: before / now / reference builds, bugs A B C, the same fresh islands (seeds W0..W0+NW-1).
# sh walk/web/ref_toy_run.sh [W0] [NW] [SECS] [SPIDER] -> walk/web/results/ref_toy/<build>_<bug>_s<spider>.json (4 at a time)
W0=${1:-9001}; NW=${2:-24}; SECS=${3:-90}; SP=${4:-1}; D=$(dirname "$0")
for bug in A B C; do for b in before now ref; do echo "$b $bug"; done; done | xargs -P 4 -n 2 sh -c \
  'node "$0/ref_toy_eval.js" "$1" "$2" '"$W0 $NW $SECS $SP"' > "$0/results/ref_toy/$1_$2_s'"$SP"'.json"' "$D"

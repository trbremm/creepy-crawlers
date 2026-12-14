#!/bin/sh
# The whole experiment on 4 cores: four shards, then the merge. About half an hour.
cd "$(dirname "$0")/.." || exit 1
for i in 0 1 2 3; do SHARD=$i/4 node bodygen/experiment.cjs > bodygen/results/${OUT:-effect}.shard$i.log 2>&1 & done
wait
MERGE=4 node bodygen/experiment.cjs | tee bodygen/results/${OUT:-effect}.log

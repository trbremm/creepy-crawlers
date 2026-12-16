#!/bin/sh
# Run the kraken experiment in 4 shards and merge: sh kraken/run.sh [OUT]
OUT=${1:-first}; cd "$(dirname "$0")/.." || exit 1
for i in 0 1 2 3; do OUT=$OUT SHARD=$i/4 node kraken/experiment.cjs & done; wait
OUT=$OUT MERGE=4 node kraken/experiment.cjs

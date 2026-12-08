#!/bin/bash
# train the tape and head ribbons, 3 seeds each
cd "$(dirname "$0")"
{ for s in 1 2 3; do for p in tape head; do echo "PART=$p SEED=$s python tmrib.py > logs/tmrib_${p}_s$s.log 2>&1"; done; done; } | xargs -P 4 -I{} bash -c "{}"

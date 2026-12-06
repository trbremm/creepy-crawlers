#!/bin/bash
# run the queue for $1 seconds, then stop it (runs resume from their per-generation checkpoints next time)
cd "$(dirname "$0")"; Q=${Q:-./m24_queue.sh}
setsid $Q > /dev/null 2>&1 & sleep "${1:-560}"
pkill -f "tentbody.py|tentskill.py"; pkill -f "$(basename $Q)"; sleep 2
for f in results/logs/*_m24*.log results/logs/*motor3s.log; do printf "%s %s\n" "$(basename $f .log)" "$(grep -E '^gen|^---|resumed|exists' $f | tail -1 | cut -c1-60)"; done
ls runs/*_m24*_last.npz runs/*motor3s*_last.npz 2>/dev/null | while read f; do /home/user/venv/bin/python -c "import numpy as np,sys; print(sys.argv[1].split('/')[-1], int(np.load(sys.argv[1],allow_pickle=True)['gen']))" $f; done

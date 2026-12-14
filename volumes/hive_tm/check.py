"""Run from repository root with python -m volumes.hive_tm.check [--train]."""
import json
from pathlib import Path
import subprocess
import sys
from tm.tm import TABLE

root = Path(__file__).parent
counter = []
for state in range(1, 4):
    for symbol in range(3):
        write, move, new = TABLE[state, symbol]
        counter.append([write, move + 1, new - 1])

# A second program on blank tape. Treat explicit zeros as blank as well.
alternate = [[1,2,1],[1,0,1],[1,2,1],
             [1,0,0],[1,2,2],[1,0,0],
             [0,1,2],[1,1,2],[2,1,2]]
teacher = json.dumps(dict(counter=counter, alternate=alternate))
if '--train' in sys.argv:
    result = subprocess.check_output(['node', str(root/'school.cjs')], input=teacher, text=True)
    records = json.loads(result)
    (root/'brains.json').write_text(json.dumps(records, indent=2)+'\n')
subprocess.run(['node', str(root/'verify.cjs')], input=teacher, text=True, check=True)

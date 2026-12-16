"""Move one dot at a time across the origin, keeping six in total."""
from pathlib import Path
import json
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2]))
from pandora.hive import consult
from pandora.tips import anatomy
from mendel.unary import Unary

reader = Unary(anatomy()[1])
with (here / 'six.jsonl').open('x', encoding='utf8') as log:
    for left in range(7):
        parent = reader.write([left, 6-left])
        child = consult('', 'Play with the genome code.\n\n' + parent, 185,
                        grammar='root ::= "."{0,14} "|" "."{0,14}')
        row = dict(parent=parent, child=child, lengths=reader.read(child))
        print(json.dumps(row), file=log, flush=True)
        print(row, flush=True)

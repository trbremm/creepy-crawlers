"""Run from the repo root with python results/2026-12-16/telephone/play.py"""
from pathlib import Path
import json
import sys
import time

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2]))
from pandora.hive import consult
from pandora.tips import anatomy
from mendel.unary import Unary

# Prediction before running: greedy decoding will repeat the right-heavy
# limit after one turn. Any later change would disprove that fixed point.
reader = Unary(anatomy()[1])
grammar = 'root ::= "."{0,14} "|" "."{0,14}'
parent = '...|...'
with (here / 'turns.jsonl').open('x', encoding='utf8') as log:
    for turn in range(1, 51):
        start = time.monotonic()
        child = consult('', 'Play with the genome code.\n\n' + parent, 40, grammar=grammar)
        lengths = reader.read(child)
        assert max(lengths) <= 14 and reader.write(lengths) == child
        row = dict(turn=turn, parent=parent, child=child, lengths=lengths,
                   seconds=round(time.monotonic()-start, 3))
        print(json.dumps(row), file=log, flush=True)
        print(turn, child, flush=True)
        parent = child

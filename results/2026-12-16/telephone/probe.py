"""Independent probes. Does the response follow the number of dots?"""
from pathlib import Path
import json
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2]))
from pandora.hive import consult
from pandora.tips import anatomy
from mendel.unary import Unary

reader = Unary(anatomy()[1])
single = 'root ::= "."{0,14} "|" "."{0,14}'
batch = r'''root ::= strand ("\n" strand){2,5}
strand ::= "."{0,14} "|" "."{0,14}'''
with (here / 'probes.jsonl').open('x', encoding='utf8') as log:
    for parent in ['......|', '.|.', '.....|.....', '|', '|..............', '...|...']:
        grammar = batch if parent == '...|...' else single
        result = consult('', 'Play with the genome code.\n\n' + parent, 185, grammar=grammar)
        lengths = [reader.read(t) for t in result.splitlines()]
        row = dict(parent=parent, children=result.splitlines(), lengths=lengths)
        print(json.dumps(row), file=log, flush=True)
        print(row, flush=True)

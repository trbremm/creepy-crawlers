"""Run from the repo root with python results/2026-12-16/telephone-pieces/expand.py"""
import json, random, sys
from pathlib import Path
here = Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[2]))
from pandora.hive import consult
from mendel import frankenbolt as dna

# Prediction: start at position 3 and cycle through the presented list.
# A different start challenges the offset. A skipped successor breaks the cycle.
card=dna.write()
version=card.pop('format')
original=[f'{k}={v}' for k,v in card.items()]
assert (here/'strand.txt').read_text().splitlines()==((here/'prompt.txt').read_text().splitlines()[:8]*2)[2:10]
with (here/'expansion.jsonl').open('x') as log:
    for seed,n in [(42,4),(42,8),(42,12),(42,16),(43,8),(44,8),(45,8),(43,16),(44,16),(45,16),(42,24),(42,32)]:
        pieces=original.copy()
        random.Random(seed).shuffle(pieces)
        prompt='\n'.join(pieces+[f'length {n}'])
        grammar = r'root ::= piece ("\n" piece){%d}'%(n-1)+'\npiece ::= '+' | '.join(map(json.dumps,pieces))
        result=consult('',prompt,25*n,grammar=grammar).splitlines()
        assert len(result)==n
        positions=[pieces.index(p)+1 for p in result]
        cycle=all(b==a%8+1 for a,b in zip(positions,positions[1:]))
        complete=len(set(result))==len(result)==8
        if complete:
            child=dict(format=version)
            for piece in result:
                k,v=piece.split('=')
                child[k]=json.loads(v)
            assert dna.say_back(dna.grow(child))==child
        row=dict(seed=seed,length=n,pieces=pieces,result=result,positions=positions,cycle=cycle,complete=complete)
        print(json.dumps(row),file=log,flush=True)
        print(seed,n,''.join(map(str,positions)),cycle,flush=True)

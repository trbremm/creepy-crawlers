"""Keep alias assignment fixed and exchange only the two integer values."""
import json,sys
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[2]))
from pandora.hive import consult
from mendel import frankenbolt as dna
swapped=dna.write(diffusion=1,cloud=3)
assert dna.say_back(dna.grow(swapped))==swapped
cases=[r for r in map(json.loads,(here/'aliases.jsonl').read_text().splitlines()) if r['length']==8 and r['shift']==0]
assert len(cases)==4
with (here/'alias-values.jsonl').open('x') as out:
    for row in cases:
        prompt=row['prompt'].replace('G=3','G=1').replace('A=1','A=3')
        pieces=prompt.splitlines()[:-1]
        assert set(pieces)=={f'{v}={swapped[k]}' for k,v in row['names'].items()}
        grammar=r'root ::= piece ("\n" piece){7}'+'\npiece ::= '+' | '.join(map(json.dumps,pieces))
        reply=consult('',prompt,200,grammar=grammar).splitlines()
        assert len(reply)==8 and set(reply)<=set(pieces)
        print(json.dumps(dict(seed=row['seed'],prompt=prompt,reply=reply)),file=out,flush=True)
        print(row['seed'],reply,flush=True)

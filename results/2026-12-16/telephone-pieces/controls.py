"""Check the first choice under a swap of two valid values or grammar order."""
import json,sys
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[2]))
from pandora.hive import consult
from mendel import frankenbolt as dna
swapped=dna.write(diffusion=1,cloud=3)
assert dna.say_back(dna.grow(swapped))==swapped
with (here/'controls.jsonl').open('x') as out:
    for row in map(json.loads,(here/'expansion.jsonl').read_text().splitlines()):
        if row['length']!=8: continue
        for change in ['swap','reverse']:
            pieces=row['pieces']
            if change=='swap':
                pieces=[k+'='+str(swapped[k]) for k in (p.split('=')[0] for p in pieces)]
            choices=pieces if change=='swap' else pieces[::-1]
            grammar=r'root ::= piece ("\n" piece){7}'+'\npiece ::= '+' | '.join(map(json.dumps,choices))
            prompt='\n'.join(pieces+['length 8'])
            partial=consult('',prompt,20,grammar=grammar)
            assert '\n' in partial
            first=partial.splitlines()[0]
            print(json.dumps(dict(seed=row['seed'],change=change,pieces=pieces,first=first,partial=partial)),file=out,flush=True)
            print(row['seed'],change,first,flush=True)

"""Run from repo root with python results/2026-12-16/telephone-pieces/aliases.py"""
import json,sys
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[2]))
from pandora.hive import consult
from mendel import frankenbolt as dna

# Prediction: diffusion loses its lead when names disappear. If the
# same letter leads across rotations, its identity predicts the choice.
# Holding one shuffle fixed lets each gene wear every letter once.
rows=list(map(json.loads,(here/'expansion.jsonl').read_text().splitlines()))
card=dna.write()
version=card.pop('format')
symbols='ABCDEFGH'
fixed=next(r for r in rows if r['seed']==42 and r['length']==8)
with (here/'aliases.jsonl').open('x') as out:
    for row,shift in [(r,0) for r in rows]+[(fixed,i) for i in range(1,8)]:
        names=dict(zip(card,symbols[shift:]+symbols[:shift]))
        pieces=row['pieces']
        assert set(pieces)=={f'{k}={v}' for k,v in card.items()}
        masked=[names[k]+'='+v for k,v in (p.split('=') for p in pieces)]
        decode=dict(zip(masked,pieces))
        n=row['length']
        grammar=r'root ::= piece ("\n" piece){%d}'%(n-1)+'\npiece ::= '+' | '.join(map(json.dumps,masked))
        prompt='\n'.join(masked+[f'length {n}'])
        reply=consult('',prompt,25*n,grammar=grammar).splitlines()
        assert len(reply)==n
        result=[decode[x] for x in reply]
        positions=[pieces.index(p)+1 for p in result]
        complete=len(set(result))==len(result)==8
        if complete:
            child=dict(format=version)
            for piece in result:
                k,v=piece.split('=')
                child[k]=json.loads(v)
            assert dna.say_back(dna.grow(child))==child
        record=dict(seed=row['seed'],length=n,shift=shift,names=names,prompt=prompt,reply=reply,
                    result=result,positions=positions,complete=complete)
        print(json.dumps(record),file=out,flush=True)
        print(row['seed'],n,shift,''.join(p[0] for p in reply),result[0],positions[0],flush=True)

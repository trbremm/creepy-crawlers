import json, random, sys
from pathlib import Path
here = Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[2]))
from pandora.hive import consult
from mendel import frankenbolt as dna
card=dna.write()
version=card.pop('format')
pieces=[f'{k}={v}' for k,v in card.items()]
random.Random(42).shuffle(pieces)
prompt='\n'.join(pieces+['length 8'])
print(prompt,flush=True)
(here/'prompt.txt').write_text(prompt)
answer=consult('',prompt,220)
(here/'reply.txt').write_text(answer,encoding='utf8')
print(answer)
grammar = r'root ::= piece ("\n" piece){7}'+'\npiece ::= '+' | '.join(map(json.dumps,pieces))
result=consult('',prompt,200,grammar=grammar)
(here/'strand.txt').write_text(result)
print(result)
assert len(result.splitlines())==8
if set(result.splitlines())==set(pieces):
    assert dna.say_back(dna.grow(dict(format=version,**card)))==dict(format=version,**card)
else:
    print('Missing',set(pieces)-set(result.splitlines()))

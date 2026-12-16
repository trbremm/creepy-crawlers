"""Run from repository root with python results/2026-12-16/telephone-full/play.py"""
from pathlib import Path
import json
import sys
import time

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2]))
from pandora.hive import consult
from mendel import frankenbolt as dna

# Prediction: greedy decoding will repeat a field and value. A second
# altered field after the first stable copy would contradict this.
# Receive one JSON field per turn, allowing the existing value.
values = {
    'cloud': '[1-3]',
    'eligibility_ms': '([5-9][0-9] | [1-9][0-9]{2} | "1"[0-9]{3} | "2"[0-4][0-9]{2} | "2500")',
    'recovery_ms': '([1-8][0-9]{2} | "900")',
    'plasticity': '("0" ("." [0-9]{1,6})? | "1" (".0")?)',
    'yield_strain': '("0" ("." ("0" ([0-4] [0-9]{0,6} | "5")?))?)',
    'contraction': '("0" ("." ("0" [0-9]{0,5} | "1" ([0-7] [0-9]{0,4} | "8")?))?)',
    'diffusion': '([0-5] ("." [0-9]{1,6})? | "6" (".0")?)',
    'drive_mps': '"0.0" ([2-7] [0-9]{0,5} | "8")',
}
grammar = 'root ::= "{" (' + ' | '.join(json.dumps(json.dumps(k)+': ')+' '+v for k,v in values.items()) + ') "}"'
parent = dna.write()
assert set(values) == set(parent)-{'format'}
# Independent of the chain. Hold the card constant except recovery time,
# then change only the reply format on the original card.
full = 'root ::= ' + json.dumps('{"format": "frankenbolt-v1"') + ' ' + ' '.join(json.dumps(', '+json.dumps(k)+': ')+' '+v for k,v in values.items())+' "}"'
with (here/'probes.jsonl').open('x',encoding='utf8') as log:
    for ms,shape in [(150,grammar),(800,grammar),(420,full)]:
        card = dna.write(recovery_ms=ms)
        answer = consult('', 'Play with the genome code.\n\n'+json.dumps(card), 220, grammar=shape)
        child = dna.write(**(card|json.loads(answer)))
        assert dna.say_back(dna.grow(child)) == child
        row = dict(parent=card,answer=answer,child=child,changed=child!=card)
        print(json.dumps(row),file=log,flush=True)
        print(answer,child!=card,flush=True)

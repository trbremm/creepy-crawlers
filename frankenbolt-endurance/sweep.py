"""One live history, held temperature and matched internal fluctuations."""
import json
from pathlib import Path
import sys
import torch

here = Path(__file__).parent
sys.path.insert(0,str(here.parent))
from pandora.endurance_play import learn
from pandora.endurance import batch

torch.set_num_threads(1)
with torch.no_grad():
    row,texture = learn(True)
    body,gate,_ = row
    bs,gs = body.rng.bit_generator.state,gate.rng.bit_generator.state
    out = {}
    for tag,rep,arm in (("fresh",False,"long"),("repeated",True,"long"),
                        ("without drive",True,"boredom"),("half",True,"half"),
                        ("near",True,"near")):
        results = []
        for tick in range(20,91,5):
            body.rng.bit_generator.state = bs
            gate.rng.bit_generator.state = gs
            e = batch([row],texture,[(0,(tick/100,.45))],[rep],[arm])[0]
            results.append([tick/100, bool(e["delivered"]), e["field"],e["final"]])
        print(tag, [r[0] for r in results if r[1]])
        out[tag] = results
if "--save" in sys.argv:
    (here/"sweep.json").write_text(json.dumps(out,indent=2)+"\n",encoding="utf8")
else:
    assert out==json.loads((here/"sweep.json").read_bytes())

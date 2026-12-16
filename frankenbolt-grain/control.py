"""Matched interventions on the two faces of one forecast."""
import copy
import json
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from pandora.grain import crossing
from pandora.grain_play import fresh

animal = fresh()
for _ in range(10):
    crossing(animal,9,9,-1,0,"live")
out = {}
for arm in ("intact","inverted","cancel","restored"):
    fork = copy.deepcopy(animal)
    contact = fork.layers[-1]
    if arm in ("inverted","restored"):
        contact.rest[:] = -contact.rest[::-1].copy()
    if arm == "restored":
        contact.rest[:] = -contact.rest[::-1].copy()
    fork.start()
    needs = np.array([.90,.20])
    first = fork.launch(needs,-1)
    assert first["span"]==9 and first["level"]==len(fork.layers)-1
    assert first["request"][0]<0
    for t in range(9):
        needs -= np.array([.035,-.035])
        if arm=="cancel":
            if t==2:
                needs[0] += .15
            if t==6:
                needs[0] -= .15
    feedback = fork.listen(needs,9,"live")
    fork.start()
    after = fork.launch(np.array([.90,.20]),-1)
    out[arm] = dict(first=first, feedback=feedback, next_span=after["span"])
assert out["intact"]==out["restored"]
assert out["intact"]["first"]["request"]==out["inverted"]["first"]["request"]
assert out["intact"]["next_span"] == out["cancel"]["next_span"] == 9
assert out["inverted"]["next_span"] < 9
if "--save" in sys.argv:
    (HERE/"control.json").write_text(json.dumps(out,indent=2)+"\n",encoding="utf8")
else:
    assert json.loads((HERE/"control.json").read_bytes()) == out
print({k:v["next_span"] for k,v in out.items()})

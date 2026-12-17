"""Build an offline viewer from saved trials without rerunning or selecting a model."""
from pathlib import Path
import json
from rocking import evaluate,worlds
import numpy as np
root=Path(__file__).parent
def load(name):
    return json.loads((root/'results'/f'{name}-v1.json').read_text())
data=load('investigate')
model=load('balance-reflex')[0]
body=worlds(908721,240)
data['angles']={}
for mode in ['passive','local','remote']:
    w=np.array([model['weights']]) if mode=='remote' else None
    trace=evaluate(body,mode,w,True)[2]
    data['angles'][mode]=[round(r[3]*180/np.pi,4) for r in trace]
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pandora.ship import refresh_data
refresh_data("bolt/listen-twice.html", {"trials": json.dumps(data, separators=(",", ":"))})

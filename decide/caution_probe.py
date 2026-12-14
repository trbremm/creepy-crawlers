"""Same current fields, independently varied earlier encounter and hunger histories."""
from adaptive_caution import Adjustable, DEST, SEEDS, frozen, load
import numpy as np
import torch
import json
from pathlib import Path
import sys


@torch.inference_mode()
def probe(folder):
    # Four pasts per arm. The final second and query tick match exactly.
    contexts = [(fear,hunger) for fear in (.01,.30) for hunger in (.08,.18)]
    gate = Adjustable(36,load(),frozen(folder))
    current = np.tile([[.15,.5],[.10,0.]],(36,1,1))
    past = current.copy()
    past[:,1,0],past[:,0,0] = np.tile(contexts,(9,1)).T
    for _ in range(190):
        gate.step(past)
    for _ in range(10):
        gate.step(current)
    answer = gate.step(current).reshape(9,4,2)
    assert np.ptp(answer[:,:,1])<1e-6
    logs = gate.log[0].reshape(9,4,3)
    assert np.max(np.ptp(logs[6:,:,2],axis=1))==0
    result = dict(past=contexts,current=current[0].tolist(),readings=logs.tolist(),
                  commands=answer.tolist(),seeds=list(SEEDS))
    for j,s in enumerate(SEEDS):
        y = logs[j+3,:,2].reshape(2,2)
        print(s,"mix",y.round(4),"fear effect",(y[1]-y[0]).round(4),
              "hunger effect",(y[:,1]-y[:,0]).round(4),"flee",answer[j+3,:,0].round(4))
    (folder/"probe.json").write_text(json.dumps(result,indent=1))
    return result


if __name__=="__main__":
    probe(Path(sys.argv[1]) if len(sys.argv)>1 else DEST)

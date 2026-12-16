"""Paired amplitude and orientation changes, with the original frozen heads."""
import json
from pathlib import Path
import numpy as np
from .receiver_cases import develop, examples, EXAM
from volumes.receiver import Receiver
from volumes.material import Tissue


def test_transfer(folder):
    results = []
    for seed in range(1,4):
        cp = json.loads((folder/f"reader-{seed}.json").read_bytes())
        source,board = develop(cp["recipe"])
        m = Receiver(board,cp["recipe"])
        first = Tissue(source)
        tests = {}
        for case,args in dict(repeat={}, rotated=dict(angle=np.pi/12),
                              wide=dict(low=.11,high=.75), loud=dict(low=1.3,high=2.)).items():
            data = examples(source,2953,6,EXAM,**args)
            x,q,y = (data[k] for k in ("shape","probe","target"))
            pair = m.respond(x,q,cp["learned"])
            base = (data["single"]-cp["single"]["center"])@cp["single"]["weights"]
            tests[case] = [float(np.mean((v>0)==(y>0))) for v in (pair,base)]
        # Measure actual fraction of sensory points hitting the release ceiling.
        sites = np.array(first.w["fa"])[first.fields]
        tests["clipping"] = {}
        for a in (.39,.75,1.3,2.):
            active = (sites@np.array([a,0]))
            tests["clipping"][a] = float(np.mean(active[active>0]>=1))
        results.append(tests)
        print(seed,tests,flush=True)
    (folder/"transfer.json").write_text(json.dumps(results),encoding="utf8")


if __name__=="__main__":
    import sys
    test_transfer(Path(sys.argv[1]))

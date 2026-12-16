"""Post hoc test of competing trace amplitude at fixed source and order."""
import json,gzip
from pathlib import Path
import numpy as np
from .reciprocal import ROOT,SOURCE,SEEDS,EPS,Loop,run_arm,reciprocal

folder=ROOT/"frankenbolt-recursive"

def winner(x,targets):
    size=np.linalg.norm(x)
    if size<=EPS:return -1
    alignment=np.abs(targets@x)/size
    if abs(alignment[0]-alignment[1])<1e-8:return -1
    return int(np.argmax(alignment))


def audit():
    board=reciprocal.grow(json.loads((folder/"genome.json").read_bytes()))
    counts=dict(eligible=0,agree=0,strong=0,swapped=0,follow_both=0)
    for seed in SEEDS:
        with gzip.open(SOURCE/f"{seed}.json.gz") as f:events=json.load(f)["events"]
        pairs=json.loads((folder/f"{seed}.json").read_bytes())
        for i,pair in enumerate(pairs):
            y=np.array([r["target"] for r in pair])
            sizes=np.linalg.norm(y,axis=1)
            if min(sizes)<=EPS:continue
            unit=y/sizes[:,None]
            counts["eligible"]+=1
            strong=int(np.argmax(sizes))
            observed=[winner(r["both"]["trace"][-1],unit) for r in pair]
            swapped=[]
            for j in (0,1):
                h=Loop(board)
                for event in events[i:i+2]:h.experience(event)
                for k in (1-j,j):
                    h.observer.receive(events[i+k],unit[k]*sizes[1-k],h.observer.normals[1])
                swapped.append(winner(run_arm(board,h,"both")["trace"][-1],unit))
            counts["agree"]+=int(observed[0]==observed[1]!=-1)
            counts["strong"]+=int(observed==[strong,strong])
            counts["swapped"]+=int(swapped==[1-strong,1-strong])
            counts["follow_both"]+=int(observed==[strong,strong] and swapped==[1-strong,1-strong])
    print(counts)
    path=folder/"competition.json"
    if path.exists():assert json.loads(path.read_bytes())==counts
    else:path.write_text(json.dumps(counts,indent=2))

if __name__=="__main__":audit()

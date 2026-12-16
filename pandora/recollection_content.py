"""Same retrieval cue and observer history, two source contents of equal strength."""
import json,gzip
from pathlib import Path
import numpy as np
from .recollection import PARENT,ROOT,SEEDS,Recollection,recollection,transplant,strength


def test():
    folder=ROOT/"frankenbolt-recollection"
    board=recollection.grow(json.loads((folder/"genome.json").read_bytes()))
    results=[]
    for seed in SEEDS:
        with gzip.open(PARENT/f"{seed}.json.gz") as f:events=json.load(f)["events"]
        for i,event in enumerate(events[:-3]):
            cue={k:event[k] for k in ("history","action")}
            seen=[]
            for j in (0,1):
                brain=Recollection(board)
                brain.experience(event)
                # Manipulate only the source projection. Do not write to the observer.
                if j:
                    rest=brain.source.tissue.rest
                    rest[:]=np.roll(rest,7,axis=2)
                vector=brain.source.read(cue)
                if j and strength(vector):
                    brain.source.tissue.rest*=strength(seen[0]["in"])/strength(vector)
                v=brain.recall(cue)
                for _ in range(2):brain.recall(cue)
                for later in events[i+1:i+4]:brain.experience(later)
                sheet=transplant(board,brain.observer)
                a,b=sheet.inspect(cue)
                seen.append({"in":v,"out":b.tolist(),"external":a.tolist()})
            np.testing.assert_allclose(seen[0]["external"],seen[1]["external"],rtol=0,atol=1e-16)
            np.testing.assert_allclose(*[strength(s["in"]) for s in seen],rtol=1e-9,atol=1e-16)
            margin=min(strength(np.subtract(s["out"],seen[1-j]["in"]))-strength(np.subtract(s["out"],s["in"]))
                       for j,s in enumerate(seen))
            results.append(dict(seed=seed,t=event["t"],margin=margin,seen=seen))
    path=folder/"content.json"
    if path.exists():assert json.loads(path.read_bytes())==results
    else:path.write_text(json.dumps(results,indent=2,allow_nan=False))
    print("Both closer",sum(r["margin"]>1e-12 for r in results),"of",len(results),
          "unresolved",sum(abs(r["margin"])<=1e-12 for r in results))

if __name__=="__main__":test()

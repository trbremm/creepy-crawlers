"""Early vs late rest. Matched synthetic packets and fresh processes."""
import json
import random
import subprocess
from pathlib import Path
from .spark_adaptive import CORE, SEEDS, ROOT, core_command, gene, save


def batch(board, queries):
    payload=''.join(json.dumps(dict(board=board,**q),allow_nan=False)+'\n' for q in queries)
    data=subprocess.check_output(core_command(CORE),cwd=ROOT,input=payload.encode())
    results=[json.loads(line) for line in data.splitlines()]
    if len(results)!=len(queries) or any(row["attempts"] for row in results):
        raise ValueError("Offline worker error")
    return results


def test(seed):
    rng=random.Random(seed)
    board=gene.grow(gene.write())
    def packet(k,probe=False):
        phase=(k-16)%24
        shade=probe or k>=16 and phase<12
        z=1 if probe else 1+rng.uniform(-.002,.002)+.22*(k>=16 and phase==6)
        return dict(t=k/10,light=21.86 if shade else 28.12,velocity=[0,0],
                    ports=dict(velocity=[0,0],applied_roll=[0,0],speed=[0],accelerometer=[0,0,z]))
    frames=[packet(i) for i in range(16+8*24)]
    rows=[]
    state=None
    start=0
    for exposures in [3,8]:
        end=16+24*exposures
        state=batch(board,[dict(saved=state,samples=frames[start:end])])[0]["state"]
        start=end
        modes=["none","uniform","priority"]
        rests=batch(board,[dict(saved=state,rest=m) for m in modes])
        probes=[dict(saved=r["state"],samples=[packet(k,True) for k in range(end,end+11)],
                     cut=dict(freeze=True)) for r in rests]
        trials=batch(board,probes)
        if batch(board,[probes[-1]])[0]!=trials[-1]:
            raise ValueError("Restored forecast mismatch")
        def commands(trial):
            from math import degrees
            return [(round(936*r["speed"]),round(degrees(r["heading"]))%360) for r in trial["rows"]]
        for mode,rest,trial in zip(modes,rests,trials,strict=True):
            rows.append(dict(seed=seed,exposures=exposures,mode=mode,replayed=rest["replayed"],
                             forecast=trial["rows"][5]["forecast"][6],
                             different=sum(a!=b for a,b in zip(commands(trial),commands(trials[0]),strict=True))))
    return rows


if __name__=="__main__":
    import sys
    result=[row for seed in SEEDS for row in test(seed)]
    save(Path(sys.argv[1]),result)
    for r in result:
        print(r['seed'],r['exposures'],r['mode'],round(r['forecast'],5),r['different'])

"""Post-hoc controls on the two replay arms. No further fitting."""
import sys
import gzip
import json
import tempfile
from pathlib import Path
import copy
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from pandora.exception import SEEDS, terrain, start, test, encounter, tick, checkpoint
from mendel.exception import grow


def guard(event, args):
    if event.startswith(("socket.", "subprocess.", "os.system")):
        raise RuntimeError(event)


def study(folder, board, seed, out, mode="local"):
    saved = json.loads(gzip.decompress((folder/f"{seed}.json.gz").read_bytes()))
    ref = next(r for r in saved if r["mode"]==mode)
    env, good = terrain(seed), ref["good"]
    b, body = start(board, seed, folder, mode)
    body, event = encounter(b,env,body,good,1.65)
    for i in range(80,160):
        body, _ = tick(b,env,body,i)
    # Checkpoint the two additional state arrays alongside the parent archive.
    checkpoint(out/f"prior-{seed}.npz",b,body)
    np.savez(out/"marks.npz", ttl=b.tissue.ttl, shield=b.tissue.shield)
    b, body = start(board, seed, out, mode)
    with np.load(out/"marks.npz") as tags:
        b.tissue.ttl, b.tissue.shield = tags["ttl"], tags["shield"]
    assert test(b,env,good)==ref["delayed"]
    for arm in ("replay","both"):
        twin, load = copy.deepcopy(b), body
        for i in range(160,192):
            load, _ = tick(twin, env, load, i, arm)
        first = test(twin,env,good)
        assert first==ref["forks"][arm]["first"]
        for open_only in (False,True):
            for future in ("lasting","accident"):
                brain, strip, state = copy.deepcopy(twin), copy.deepcopy(env), load
                if future=="lasting":
                    strip[0][0][0][1][good] = 1.65
                events = []
                for i in range(16):
                    k = 192 if open_only or i==0 else 79
                    strip[1][k]=(0, 1 if i%4==3 else 0)
                    state, e = tick(brain,strip,state,k)
                    events.append(e)
                now = test(brain,env,good)
                if not open_only:
                    assert dict(events=events,end=now)==ref["forks"][arm][future]
                # Read the same fields immediately with confidence restored.
                ttl = brain.tissue.ttl.copy()
                brain.tissue.ttl.fill(0)
                unrestricted = test(brain,env,good)
                brain.tissue.ttl = ttl
                for i in range(128):
                    state, _ = tick(brain,env,state,210+i,"rest")
                assert not brain.tissue.ttl.any() and not brain.tissue.shield.any()
                yield dict(seed=seed,arm=arm,open=open_only,future=future,good=good,
                           retries=sum(e["j"]==0 and e["side"]==good for e in events),
                           now=now,unrestricted=unrestricted,late=test(brain,env,good))


if __name__=="__main__":
    sys.addaudithook(guard)
    folder=HERE/"result"
    board=grow(json.loads((folder/"genome.json").read_bytes()))
    with tempfile.TemporaryDirectory() as name:
        rows=[row for seed in SEEDS for row in study(folder,board,seed,Path(name))]
    for a in ("replay","both"):
        for o in (False,True):
            for f in ("lasting","accident"):
                group=[r for r in rows if (r["arm"],r["open"],r["future"])==(a,o,f)]
                print(a,o,f,sum(r["retries"]>0 for r in group),end=" ")
                for stage in ("now","unrestricted","late"):
                    scores=[[(r[stage][k]==r["good"])==(k!="target" or f=="accident")
                             for k in ("target","trained","new")] for r in group]
                    print(stage,np.sum(scores,axis=0),sum(map(all,scores)),end=" ")
                print()
    (HERE/"followup.json").write_text(json.dumps(rows,indent=2)+"\n")

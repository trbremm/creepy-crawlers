"""Fork one adult and change only how much protection the one-off contacts get."""
from .grain import ROOT
import json
import numpy as np
from .rare import SEEDS,FORKS,world,life,checkpoint,tick,probe

ROOT_DIR = ROOT/"frankenbolt-rare/result"


def addresses(b,env):
    ids = []
    for z in range(2):
        for j in (6,7):
            h = b.stationary.copy()
            h[0] = env[0][z][j][0]
            idx = []
            for m in b.motors:
                w = b.tissue.key(h,m)
                if w.max()>b.tissue.cfg["match"]:
                    idx.append(int(w.argmax()))
            ids.append(idx)
    return ids


def fork(seed,arm,swap=False):
    env = world(seed)
    b = life(json.loads((ROOT_DIR/"board.json").read_bytes()),seed,"adaptive")
    body = checkpoint(ROOT_DIR/f"adult-{seed}.npz",b)
    if swap:
        pairs = addresses(b,env)
        flat = [i for pair in pairs for i in pair]
        assert all(len(pair)==1 for pair in pairs) and len(set(flat))==4
        b.tissue.credit[flat] = b.tissue.credit[[flat[1],flat[0],flat[3],flat[2]]]
    for i in range(160,192):
        body,e = tick(b,env,body,i,None if arm=="wake" else arm)
    return b,env


def test(b,env,erase=False):
    state = b.rng.bit_generator.state
    t = b.tissue
    store = t.rest.copy()
    if erase:
        for idx in addresses(b,env)[::2]:
            t.rest[:,idx] = 0.
    counts = []
    for z in range(3):
        tex,p = env[0][z][6]
        b.rng.bit_generator.state = state
        n = 0
        for _ in range(32):
            a = b.approach(tex,np.array([1.,0.]),probe=True)
            n += int(p[int(a["request"][0]>0)]<0)
        counts.append(n)
    t.rest = store
    b.rng.bit_generator.state = state
    return counts


if __name__=="__main__":
    print("Seed 4101 to 4132, arm and intervention. Try 4101 both keep, 4101 both swap or 4101 both erase.")
    while True:
        try:
            line = input("> ").strip()
            if line=="q":
                break
            seed,arm,action = line.split()
            seed = int(seed)
            if seed not in SEEDS or arm not in (*FORKS,"all") or action not in ("keep","swap","erase"):
                raise ValueError()
        except EOFError:
            break
        except ValueError:
            print("Try wake, rest, replay, prune, both or all with keep, swap or erase.")
            continue
        print("Correct turns / 32 at old, recent and novel high-stakes contacts")
        for a in FORKS if arm=="all" else (arm,):
            b,env = fork(seed,a,action=="swap")
            print(a,test(b,env,action=="erase"))

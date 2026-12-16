"""Replay a life up to its first strain. Remove past contacts and let it move again."""
import gzip
import json
import numpy as np
from volumes.incidental import Walker
from .incidental import ROOT, terrain, strain, step


def load():
    root = ROOT/"frankenbolt-incidental/result"
    rows = json.loads(gzip.decompress((root/"lives.json.gz").read_bytes()))
    return json.loads((root/"board.json").read_bytes()),{r["seed"]:r["events"] for r in rows if r["arm"]=="all"}


def arrive(board,seed,events,omit=()):
    world = terrain(seed)
    brain = Walker(board,seed+10000,"all")
    site,load = 0,np.zeros(2)
    for t,e in enumerate(events):
        if strain(load).any():
            return t,brain,world,site,load
        old = brain.tissue.rest.copy() if t in omit else None
        site,load,actual = step(brain,world,site,load)
        assert actual["request"]==e["request"] and actual["motion"]==e["motion"]
        if old is not None:
            # Omit only the write. Age every other contact as usual.
            brain.tissue.rest[:] = old*brain.tissue.s["retention"]
    return None


def main():
    board,rows = load()
    print("Enter a seed 4101 to 4132, then keep, skip, place, or a zero-based contact number. q exits.")
    while True:
        try:
            line = input("> ").strip()
            if line=="q":
                return
            seed,mode = line.split()
            seed = int(seed)
            events = rows[seed]
            result = arrive(board,seed,events)
            if result is None:
                print("No strain in the observation period.")
                continue
            t,brain,world,site,body_load = result
            prior = [i for i,e in enumerate(events[:t-1]) if e["site"]==site]
            if mode!="keep":
                omit = range(t-1) if mode=="skip" else prior if mode=="place" else [int(mode)]
                if any(i<0 or i>=t-1 for i in omit):
                    raise ValueError()
                _,brain,world,site,body_load = arrive(board,seed,events,omit)
        except (ValueError,KeyError):
            print("Try a valid seed and keep, skip, place or a harmless contact number.")
            continue
        except EOFError:
            return
        print("First strained move",t,"at site",site,"prior harmless visits",prior)
        print("Move   From   Direction   Remaining strain")
        for i in range(t,min(t+12,len(events))):
            site,body_load,e = step(brain,world,site,body_load)
            print(f"{i:4}   {e['site']:4}   {e['motion']:+9}   {np.linalg.norm(strain(body_load)):.5f}")


if __name__=="__main__":
    main()

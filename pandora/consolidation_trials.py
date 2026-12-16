"""Prepare shared trials. The learner gets one requested observation at a time."""
from concurrent.futures import ThreadPoolExecutor
from itertools import combinations
import sys
import torch
from mendel import design_school, horizon_transfer
from .composition import twin
from .horizon_lives import simulate
from .horizon_imagine_run import measurements
from .horizon_transfer import HOME, read, save


def worlds(task):
    if task=="motion":
        board = design_school.grow(design_school.write(read(HOME/"slip/genome.json")))
        cases = twin(board,warm=3,seeds=list(range(58101,58125)))
        assert [c["seed"] for c in cases]==[i for i in range(58101,58125) for _ in range(2)]
        return cases
    assert task=="memory"
    torch.set_num_threads(1)
    board = horizon_transfer.grow(horizon_transfer.edit(read(HOME/"fine/genome.json")))
    def life(seed):
        episodes,checks = simulate(board,seed)
        return dict(seed=seed,data=list(map(list,episodes)),checks=checks)
    with ThreadPoolExecutor(3) as pool:
        return list(pool.map(life,range(58201,58225)))


def prefix(n,m):
    subsets = list(combinations(range(1,m),3))
    return [(i,0) for i in (0,*subsets[n%len(subsets)])]


def menu(n,i,k):
    first = 1+n%(k-1)
    return first,[(j,s) for j in range(1,k) if j!=first for s in ((0,1) if i else (1,))]


def prepare(task,verify):
    batch = worlds(task)
    save("confirm-worlds-"+task,batch,verify)
    print(task,"experiences saved",flush=True)
    m,k = (6,7) if task=="motion" else (5,4)
    measure = measurements(task,batch)
    records = []
    for n in range(12):
        start = prefix(n,m)
        i,_ = min(start,key=lambda c:(measure(n,*c).mean(),c))
        first,options = menu(n,i,k)
        cells = start+[(i,first)]+[((i,0)[s],j) for j,s in options]
        assert len(set(cells))==len(cells)
        records.append([[a,b,measure(n,a,b).tolist(),measure(n+12,a,b).tolist()] for a,b in cells])
        print(task,n,flush=True)
    save("confirm-trials-"+task,records,verify)


if __name__=="__main__":
    prepare(sys.argv[1],"--verify" in sys.argv)

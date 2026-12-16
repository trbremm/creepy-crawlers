"""Teach the explorer from old experiments, then transplant resting shape only."""
import hashlib
from itertools import product
import sys
import numpy as np
from mendel import horizon_imagine as dna
from volumes.horizon_imagine import Futures
from .horizon_transfer import HOME, OUT, read, save

TASKS = ("motion","memory")


def archive(task):
    old = read(HOME/"designers/exams.json")
    trace = read(OUT/("trace-"+task+".json"))["table"]
    rows = (old["physical"]+trace if task=="motion" else old["memory"]+trace[:4])
    return np.array(rows)[:,:,:,:2]*30


def teach(task,board,verify):
    grid = archive(task)
    n,m,k,_ = grid.shape
    tissue = Futures(board,k-1)
    events = list(product(range(n),range(1,m),range(1,k)))
    rng = np.random.default_rng(213)
    for _ in range(board["explorer"]["passes"]):
        for index in rng.permutation(len(events)):
            world,i,j = events[index]
            tissue.experience(i,grid[world,[i,0],0],j,grid[world,[i,0],j])
    path = OUT/("imagine-"+task+".npz")
    if not verify:
        with path.open("xb") as f:
            np.savez_compressed(f,rest=tissue.rest)
    restored = load(task,board,k-1)
    np.testing.assert_array_equal(tissue.rest,restored.rest)
    for w,i,j in events:
        base = grid[w,[i,0],0]
        np.testing.assert_array_equal(tissue.imagine(i,base,j),restored.imagine(i,base,j))
    return dict(worlds=n,writes=len(events)*board["explorer"]["passes"],
                digest=hashlib.sha256(tissue.rest.tobytes()).hexdigest())


def load(task,board,count):
    with np.load(OUT/("imagine-"+task+".npz")) as f:
        return Futures(board,count,f["rest"])


def forecasts(tissue,grid,i,base,j):
    k = tissue.count
    deltas = grid[:,:,1:]-grid[:,:,:1]
    estimates = np.array([tissue.imagine(i,base,e) for e in range(1,k+1)])
    average = grid[:,[i,0],0].mean(axis=0)
    return dict(imagine=estimates[j-1],without_edit=estimates.mean(axis=0),
                cycled=estimates[j%k],without_context=tissue.imagine(i,average,j),
                historical=deltas[:,[i,0],j-1].mean(axis=0),
                pooled=np.tile(deltas[:,:,j-1].mean(axis=(0,1)),(2,1)),
                unchanged=np.zeros_like(base))


if __name__=="__main__":
    verify = "--verify" in sys.argv
    card = dna.recipe(read(HOME/"fine/genome.json"))
    board = dna.grow(card)
    info = {task:teach(task,board,verify) for task in TASKS}
    save("imagine-frozen",dict(recipe=card,training=info,
         prediction=(OUT/"IMAGINE-PREDICTION.md").read_text()),verify)
    print(info)

"""New simulation tables for a frozen explorer, separate design and exam lives."""
from concurrent.futures import ThreadPoolExecutor
import sys
import torch
import numpy as np
from mendel import horizon_transfer as genes
from .designer import physical
from .horizon_lives import simulate
from .horizon_memory import PRIMARY, query, targets, write
from .horizon_transfer import HOME, OUT, read, save


def memory(seeds):
    torch.set_num_threads(1)
    parent = read(HOME/"fine/genome.json")
    fine = genes.grow(genes.edit(parent))
    with ThreadPoolExecutor(3) as workers:
        lives = list(workers.map(lambda seed:simulate(fine,seed),seeds))
    table = np.zeros((len(lives),5,4,3))
    for i,f in enumerate((5,1,2,3,4)):
        for j,w in enumerate((6,2,3,4)):
            board = genes.grow(genes.edit(parent,f,w))
            for n,(data,_) in enumerate(lives):
                tissue = write(board,data)
                goal = targets(data)
                def rmse(mask):
                    d = query(tissue,data,mask)-goal
                    return np.sqrt(np.mean(np.sum(d*d,axis=-1)))
                masks = [(5,)] if n<4 else PRIMARY
                table[n,i,j,:2] = np.array([rmse(()),np.mean([rmse(m) for m in masks])])/.03
    return table, [record for _,record in lives]


if __name__ == "__main__":
    task = sys.argv[1]
    assert task in read(OUT/"trace-frozen.json")
    start = 24101 if task=="motion" else 24201
    seeds = list(range(start,start+16))
    table, checks = (physical(seeds,3),[]) if task=="motion" else memory(seeds)
    assert np.isfinite(table).all()
    save("trace-"+task,dict(seeds=seeds,checks=checks,table=table.tolist()),"--verify" in sys.argv)

"""Common fresh experiences for the online explorer and all controls."""
from concurrent.futures import ThreadPoolExecutor
import sys
import torch
from mendel import design_school, horizon_transfer
from .composition import twin
from .horizon_lives import simulate
from .horizon_transfer import HOME, read, save


def generate(task):
    if task=="motion":
        board = design_school.grow(design_school.write(read(HOME/"slip/genome.json")))
        cases = twin(board,warm=3,seeds=list(range(46101,46125)))
        assert [c["seed"] for c in cases]==[i for i in range(46101,46125) for _ in range(2)]
        return cases
    assert task=="memory"
    torch.set_num_threads(1)
    board = horizon_transfer.grow(horizon_transfer.edit(read(HOME/"fine/genome.json")))
    def life(seed):
        episodes,checks = simulate(board,seed)
        return dict(seed=seed,data=list(map(list,episodes)),checks=checks)
    with ThreadPoolExecutor(3) as pool:
        return list(pool.map(life,range(46201,46225)))


if __name__=="__main__":
    task = sys.argv[1]
    save("surprise-worlds-"+task,generate(task),"--verify" in sys.argv)

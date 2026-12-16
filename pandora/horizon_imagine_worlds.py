"""Generate common experiences. No structural proposals are run here."""
from concurrent.futures import ThreadPoolExecutor
import sys
import torch
from mendel import design_school, horizon_transfer
from .composition import twin
from .horizon_lives import simulate
from .horizon_transfer import HOME, read, save


def run(verify):
    torch.set_num_threads(1)
    fine = horizon_transfer.grow(horizon_transfer.edit(read(HOME/"fine/genome.json")))
    motion = design_school.grow(design_school.write(read(HOME/"slip/genome.json")))
    cases = twin(motion,warm=3,seeds=list(range(35101,35125)))
    assert [c["seed"] for c in cases]==[i for i in range(35101,35125) for _ in range(2)]
    def life(seed):
        episodes,checks = simulate(fine,seed)
        return dict(seed=seed,data=list(map(list,episodes)),checks=checks)
    with ThreadPoolExecutor(3) as pool:
        lives = list(pool.map(life,range(35201,35225)))
    save("imagine-worlds",dict(motion=cases,memory=lives),verify)


if __name__=="__main__":
    run("--verify" in sys.argv)

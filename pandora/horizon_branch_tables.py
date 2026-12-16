"""Generate matched exam tables in the existing designer's coordinate order."""
import sys
import numpy as np
from mendel import horizon_transfer as genes
from .designer import physical
from .horizon_memory import FRESH, PRIMARY, query, targets, write
from .horizon_transfer import HOME, OUT, read, save


def memory():
    lives = read(OUT/"fresh.json")["lives"]
    base = read(HOME/"fine/genome.json")
    table = np.zeros((len(FRESH),5,4,3))
    for i,f in enumerate((5,1,2,3,4)):
        for j,w in enumerate((6,2,3,4)):
            board = genes.grow(genes.edit(base,f,w))
            for n,seed in enumerate(FRESH):
                row = lives[str(seed)]
                data = row["episodes"]
                net = write(board,data)
                def error(mask):
                    d = query(net,data,mask)-targets(data)
                    return np.sqrt(np.mean(np.sum(d*d,axis=-1)))
                full = error(())
                if (f,w) in ((5,6),(5,2)):
                    arm = row["arms"]["fine" if w==6 else "flat"]
                    np.testing.assert_allclose(full,np.linalg.norm(arm["full"]["rms"])/np.sqrt(2))
                table[n,i,j,:2] = np.array([full,np.mean([error(m) for m in PRIMARY])])/.03
    return table


if __name__ == "__main__":
    task = sys.argv[1]
    if task not in ("motion","memory"):
        raise ValueError(task)
    table = memory() if task=="memory" else physical(list(range(9701,9713)),3)
    save("branch-"+task,table.tolist(),"--verify" in sys.argv)

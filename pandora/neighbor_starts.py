"""Regional diagnostic. Change starting snapshots only, with the weights frozen."""
import json
from pathlib import Path
import sys
import torch
from pandora.mozart_neighbors import schedule, assess, generate, world, center, regional
from pandora.chord_receiver import chorus, Sources, Receiver, collect


def familiar(seed):
    board = chorus.grow(chorus.write(points=192,seed=seed,arms=["fixed"],fixed_gains=(.85,)))
    ids = world(True)[0]-32
    src = Sources(seed)
    r = Receiver(board,len(ids))
    trace = torch.zeros_like(r.x)
    for _ in range(96):
        r.step(collect(src.tick(),ids))
        trace += .08*(r.x-trace)
    return trace.double()


def main(path,loader=generate):
    torch.set_num_threads(1)
    rows = []
    for seed in range(261,267):
        x,z = loader(seed)
        y,t = [world(i)[1] for i in (False,True)]
        mean,sd = center(x)
        x = (x-mean)/sd
        perm = torch.randperm(len(x),generator=torch.Generator().manual_seed(seed))
        w = regional(x[schedule(y,perm,"mixed")])
        row = dict(seed=seed,school=assess(x,w,y),familiar=assess((familiar(seed)-mean)/sd,w,t),
                   fresh=assess((z-mean)/sd,w,t))
        print(seed,[row[k]["weaker"] for k in ("school","familiar","fresh")],flush=True)
        rows.append(row)
    path.write_text(json.dumps(rows,indent=2)+"\n",encoding="utf8")


if __name__ == "__main__":
    main(Path(sys.argv[1]))

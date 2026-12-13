"""Compare a curriculum with a permutation of the exact same batches."""
import random

from .school import HERE, STEPS, accuracy, dump, json, torch, train


def lessons(seed):
    schedule = random.Random(seed+2000)
    rng = torch.Generator().manual_seed(seed+60000)
    out = []
    for t in range(STEPS):
        n = schedule.randint(2,4 if t<200 else 7 if t<400 else 10)
        signs = 2*torch.randint(2,(64,n),generator=rng)-1
        out.append(signs*(.75+.5*torch.rand((64,n),generator=rng)))
    return out


if __name__=="__main__":
    torch.set_num_threads(1)
    records = []
    for seed in range(442,448):
        batches = lessons(seed)
        for tag in ("staged","mixed"):
            if tag=="mixed":
                random.Random(seed+3000).shuffle(batches)
            net,loss = train(seed,"local10",batches)
            print(seed,tag,accuracy(net,10),accuracy(net,14),flush=True)
            records.append(dict(seed=seed,arm="local10",tag=tag,loss=loss,state=dump(net)))
    (HERE/"long.json").write_text(json.dumps(records,allow_nan=False)+"\n",encoding="utf-8")

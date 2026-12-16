"""Longer lifetimes, unchanged yielding law. Independent runs, not continuations."""
from .unary import Path, torch, run, save
import sys

if __name__ == '__main__':
    torch.set_num_threads(1)
    folder=Path(sys.argv[1])
    for seed in range(1811,1815):
        row=run(seed,blocks=96)
        save(folder/f'long-{seed}.json',row)
        print(seed,row['parent']['texts'][:2],row['child']['summary']['live'],flush=True)


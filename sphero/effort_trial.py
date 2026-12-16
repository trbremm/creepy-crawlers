"""Explicitly arm a single predeclared comparison window."""
from pathlib import Path
import argparse
from pandora.effort import prepare,verify,load
from .box_trial import run_window,status


def trial(p,i):
    verify(p)
    boards,parent=prepare(p)
    if (p/f'run-{i}').exists():raise FileExistsError(i)
    if i==1 and not (p/'monitor.json').exists():
        from pandora.roam import save
        save(p/'monitor.json',dict(ticket=status()['ticket']))
    elif i>1:
        stop=load(p/f'run-{i-1}/stop.json')
        # A fresh ten-sample rest check precedes every window, even after delayed settling.
        if stop['reason']!='trial complete':raise RuntimeError('previous stop')
    run_window(p/f'run-{i}',boards[i-1],parent,'effort',load(p/'monitor.json')['ticket'])


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('folder',type=Path)
    parser.add_argument('--arm',type=int,required=True,choices=range(1,5))
    args=parser.parse_args()
    trial(args.folder,args.arm)


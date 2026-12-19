"""Run an extended offline dream from a selective dusk. Never open hardware."""
from pathlib import Path
from .cord_life import ROOT,founder,worker,load,checkpoint,encode,digest
import json


def run(source,folder):
    if folder.resolve().is_relative_to(ROOT.resolve()):
        raise ValueError('Keep simulations outside Git')
    folder.mkdir(parents=True,exist_ok=True)
    # The long genome changes sleep only. On waking the normal selective
    # genome can continue from this new branch of the same two lives.
    config=founder(long=True)
    normal=json.loads(encode(config))
    long=normal['board']['body']['ears']['night'].pop('long')
    states=load(source,normal,'dusk')
    origin=folder/'origin.json'
    if origin.exists():
        if digest(load(origin,normal,'dusk',1))!=digest(states):
            raise ValueError('Different starting history')
    else:
        checkpoint(origin,normal,states,1,'dusk')
    for tick in range(3000,long['ticks']+1,3000):
        target=folder/f'sleep-{tick:06}.json'
        if target.exists():
            states=load(target,config,'sleep',tick)
            continue
        with worker(config,states) as w:
            stats=w(dream=3000)
            states=w(save=True)
        checkpoint(target,config,states,tick,'sleep')
        states=load(target,config,'sleep',tick)
        print(encode(dict(tick=tick,stats=stats)).decode(),flush=True)
    if any('sleeping' in b for b in states):
        raise RuntimeError('Incomplete sleep')
    path=folder/'dawn-000001.json'
    if not path.exists():
        checkpoint(path,normal,states,1,'dawn')
    if load(path,normal,'dawn',1)!=states:
        raise ValueError('Different dawn')


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('folder',type=Path)
    args=parser.parse_args()
    run(args.source,args.folder)

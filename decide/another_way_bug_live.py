"""Matched closed-loop reaction bridge for the frozen crawling bug."""
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from another_way_live import ROOT, Reaction

sys.path.insert(0, str(ROOT / 'library'))
os.environ.setdefault('BEND', 'leaky')
os.environ.setdefault('FOLLOW', 'follow_chain_avg_s3')
import reverse as rev


def episode(job):
    kind, world_seed, part_seed, active = job
    world, target = rev.scene(kind, np.random.default_rng(world_seed), 12)
    bug = rev.Bug('B', 12, world, world_seed + 100000)
    reaction = Reaction(part_seed)
    block = round(.2 / rev.C.DT); pulse = round(1.5 / rev.C.DT)
    pending = 0; trigger = None; peak = -2.; trace = []
    for tick in range(round(8 / rev.C.DT)):
        head, eye, _ = bug.senses(target)
        distance = float(np.linalg.norm(target - head))
        if tick % block == 0:
            raw = reaction.step(distance, .1)
            peak = max(peak, raw)
            trace.append(dict(tick=tick, distance=distance, urge=raw, evidence=reaction.history))
            if active and trigger is None and raw >= .5:
                trigger = tick; pending = pulse
        if distance < rev.BG.EAT:
            break
        backward = pending > 0
        bug.step(eye, -1. if backward else 1., 0. if backward else 1.)
        pending -= int(backward)
    return dict(kind=kind, world_seed=world_seed, part_seed=part_seed, active=active,
                food=distance < rev.BG.EAT, distance=distance, trigger=trigger, peak=peak, trace=trace)


def main():
    jobs = [(kind, 72000 + 100*k + i, seed, active)
            for k, kind in enumerate(('pocket', 'wedge', 'tight')) for i in range(3)
            for seed in (1, 2) for active in (False, True)]
    with ProcessPoolExecutor(max_workers=3) as pool:
        rows = list(pool.map(episode, jobs))
    path = ROOT / 'decide/results/another_way_bug_live_20261211.json'
    with path.open('x', encoding='utf-8') as f: json.dump(rows, f, indent=1)
    for kind in ('pocket', 'wedge', 'tight'):
        for active in (False, True):
            r = [x for x in rows if x['kind'] == kind and x['active'] == active]
            print(kind, active, 'n', len(r), 'food', sum(x['food'] for x in r),
                  'trigger', sum(x['trigger'] is not None for x in r), flush=True)


if __name__ == '__main__':
    main()

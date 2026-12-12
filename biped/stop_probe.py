"""Matched stop/restart versus continuous walking for the human layered biped."""
import json, os
from pathlib import Path
import numpy as np
import world as W
import board as BD
import layers as LY

STOP, RESTART, END = 3.0, 5.5, 8.0
WORLDS = (980, 981, 982)
SEEDS = (1, 2, 3)


def run(adder, seed, world_seed, mode, gains):
    w = W.World(world_seed)
    board = BD.make_adders(adder, LY.Layered.n, seed, 1.0, np.random.default_rng(10000 + world_seed))
    b = LY.Layered(board, gains)
    trace = []
    for i in range(round(END / W.DT)):
        t = i * W.DT
        s = w.senses()
        b.speed = 0.0 if mode == 'stop_restart' and STOP <= t < RESTART else 0.8
        u = b(s)
        if i % 50 == 0:
            trace.append(dict(t=round(t, 3), x=float(s['comx']), v=float(s['comv']),
                              command=b.speed, motor_demand=float(np.dot(u, u))))
        if not w.step(u):
            break
    return dict(adder=adder, seed=seed, world=world_seed, mode=mode,
                fell=bool(w.fallen), end_time=round((i + 1) * W.DT, 3), trace=trace)


def main():
    if W.BODY != 'human':
        raise RuntimeError('Set BODY=human before starting Python')
    gains = json.loads((Path(__file__).parent / 'results/gains_layers_s1_human.json').read_text())['gains']
    rows = []
    for adder, seeds in [('exact', (0,)), ('part', SEEDS)]:
        for seed in seeds:
            for world in WORLDS:
                for mode in ('continuous', 'stop_restart'):
                    row = run(adder, seed, world, mode, gains)
                    rows.append(row)
                    print(adder, seed, world, mode, row['end_time'], 'fell', row['fell'], flush=True)
    out = Path(__file__).parent / 'results/stop_probe_20261211.json'
    with out.open('x', encoding='utf-8') as f:
        json.dump(dict(body=W.BODY, stop=STOP, restart=RESTART, end=END,
                       gains='gains_layers_s1_human.json', rows=rows), f, indent=2)

if __name__ == '__main__':
    main()

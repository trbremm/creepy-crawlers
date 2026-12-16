"""Run from root: python -m volumes.hive_tm.ribbon [path/to/recipe.json]."""
import json
from pathlib import Path
import sys
import torch


HERE = Path(__file__).resolve().parent
TM = HERE.parents[1] / 'tm'
sys.path.insert(0, str(TM))
import tmrib as rib
from memory import latch  # imports the legacy strip defaults after the 4-channel ribbons


def part(name, kind):
    if name not in {f'tmrib_{kind}_s{i}_v3' for i in (1, 2, 3)}:
        raise ValueError(name)
    net = getattr(rib, kind + '_new')(1)
    net.load_state_dict(torch.load(TM/'runs'/(name+'.pt'), weights_only=True)['state'])
    return net.eval()


def clock(c):
    n = c['copies']
    ring = latch.Ring(latch.lib.load(c['relay']), n, 1., c['placement'])
    sign = {'half': -1, 'straight': 1}[c['seam']]
    for _ in range(n + 6):
        ring.step(torch.ones(1))
    while True:
        yield int(ring.step(sign * ring.last())[0, -1] > 0)


def machine(g, limit):
    # Load the initial tape and head once. Only soft ribbon signals feed back.
    n = g['bits']
    T = n + 4
    tape, head = part(g['tape'], 'tape'), part(g['head'], 'head')
    wt, wh = tape.W(T), head.W(T)
    ht = torch.zeros(1, T * rib.K * rib.D)
    hh = torch.zeros_like(ht)
    idle = torch.zeros(1, T, 4)
    start = rib.onehot([[2,2]+[0]*n+[2,2]], 3)
    place = rib.onehot([[0]*(n+1)+[1,0,0]], 4)
    for _ in range(rib.S):
        ht = tape.step(ht, torch.cat([torch.ones(1,T,1),start], -1), wt)
    for _ in range(rib.S):
        hh = head.step(hh, rib.head_inputs(tape.out(ht,T).softmax(-1),1,place), wh)
    previous = None
    cycles = 0
    for t, phase in enumerate(clock(g['clock'])):
        if t >= limit:
            return
        if previous is None and phase:
            continue  # start on the first falling edge
        if previous == 1 and phase == 0:
            yield cycles, tape.out(ht,T).argmax(-1).numpy(), head.out(hh,T)[...,:4].argmax(-1).numpy()
            cycles = 0
        previous = phase
        cycles += 1
        tp = tape.out(ht,T).softmax(-1)
        _, enable, value = rib.head_out(head.out(hh,T))
        hh = head.step(hh, rib.head_inputs(tp,phase,idle), wh)
        ht = tape.step(ht, torch.cat([enable,value], -1), wt)


@torch.no_grad()
def check(g, limit=40000):
    import numpy as np
    # Reference lives outside the machine. Never send corrected states back.
    n = g['bits']
    x, y = rib.tm.counter_start(n)
    x = np.pad(x, ((0,0),(1,1)), constant_values=2)
    y = np.pad(y, ((0,0),(1,1)))
    lengths = set()
    tick = 0
    for tick, (duration, a, b) in enumerate(machine(g, limit), 1):
        lengths.add(duration)
        x, y = rib.tm.tm_step(x, y)
        if not (np.array_equal(x,a) and np.array_equal(y,b)):
            return 'mismatch', tick, sorted(lengths)
        if (b == rib.tm.HH).any():
            return 'halt', tick, sorted(lengths)
        if tick == 1024:
            break
    return 'budget', tick, sorted(lengths)


if __name__ == '__main__':
    recipe = json.loads((Path(sys.argv[1]) if len(sys.argv)>1 and sys.argv[1] != '--compare' else HERE/'ribbon.json').read_text())
    if '--compare' in sys.argv:
        for i in (1,3):
            g = dict(recipe, tape=f'tmrib_tape_s{i}_v3')
            for seam in ('half','straight'):
                trial = dict(g, clock=dict(g['clock'], seam=seam))
                print(i, seam, check(trial, 2100), flush=True)
    else:
        print(check(recipe))



"""Pandora two-latch school. Sensors and physics only. All intents come from tissue."""
from collections import Counter
import json
from pathlib import Path
import random

from mendel.motor_branch import write, grow
from .branch_school import train, PATHS

GOAL = "Have the Council run the experiment. Let's see if we can grow the ability to question an accepted relationship and recover from a mistake without explicitly programming it."
ROOT = Path(__file__).parent / 'results' / 'repair'
ARMS = ('intact', 'cut', 'swap', 'repeat', 'motor')
LIMIT = 8


class Cart:
    def __init__(self, mask, lamp=0, arm='intact'):
        self.mask, self.lamp, self.arm = mask, lamp, arm
        self.touch = (0, 0)
        self.moved = False
        self.log = []

    def sense(self):
        return (int(self.lamp == 1), int(self.lamp == 2), *self.touch)

    def step(self, requested):
        before = self.mask
        delivered = None if self.arm == 'motor' else requested
        if delivered in (0, 1):
            self.mask ^= 1 << delivered
            self.lamp = 0
            self.touch = (0, 0)
        elif delivered == 2:
            a, b = (1 if self.mask & k else -1 for k in (1, 2))
            self.touch = {'swap': (b, a), 'cut': (0, 0),
                          'repeat': (a, a)}.get(self.arm, (a, b))
        elif delivered == 3:
            self.moved = self.mask == 0
        self.log.append((before, requested, delivered, self.mask, self.moved))
        if delivered == 3:
            return (1. if self.moved else -1.), True
        return (-.07 if delivered == 2 else -.09), False


def develop(row, spread=1):
    net = grow(dict(write(), spread=spread), row['ports'], 71000+row['seed'])
    train(row, net.tissue.field)
    net.mature()
    return net


def lifetime(net, seed, episodes, *, sham=False, errors=1):
    rng = random.Random(seed + 81000)
    noise = random.Random(seed + 91000)
    success = 0
    for _ in range(episodes):
        mask = rng.choice((1, 2))
        cart = Cart(mask, 3-mask if rng.randrange(8) < errors else mask)
        for t in range(LIMIT):
            motor = net.act(cart.sense())
            pulse, done = cart.step(motor)
            if t == LIMIT-1 and not done:
                pulse, done = -1., True
            if sham and done:
                pulse = noise.choice((-1., 1.))
            net.consequence(pulse, None if done else cart.sense())
            if done:
                break
        success += cart.moved
    return success


def run(net, mask, lamp=0, arm='intact', budget=6):
    cart = Cart(mask, lamp, arm)
    for _ in range(budget):
        _, done = cart.step(net.act(cart.sense(), plastic=False))
        if done:
            break
    return cart


def describe(cart):
    return ''.join(str(r[1]) for r in cart.log)


def exact(cart):
    return bool(cart.moved and sum(r[2] in (0, 1) for r in cart.log)
                == cart.log[0][0].bit_count())


def exam(net):
    # Frozen, no internal state changes between actions. After a press both
    # sensors and lamp are blank. Verify every natural fork against its suffix.
    forks = {}
    for arm in ARMS:
        tests = [run(net, k, arm=arm) for k in range(4)]
        forks[arm] = dict(actions=list(map(describe, tests)), exact=list(map(exact, tests)),
                          moved=[t.moved for t in tests])
    starts = []
    for mask in (1, 2):
        for lamp in (mask, 3-mask):
            cart = run(net, mask, lamp, budget=LIMIT)
            first = next((i for i, e in enumerate(cart.log) if e[2] in (0, 1)), None)
            mistake = first is not None and cart.log[first][3] == 3
            if mistake:
                n = LIMIT - first - 1
                suffix = run(net, 3, budget=n)
                assert suffix.log == cart.log[first+1:]
            starts.append(dict(mask=mask, lamp=lamp, actions=describe(cart), moved=cart.moved,
                               mistake=mistake, recovered=bool(mistake and exact(suffix)),
                               prevented=bool(mask != lamp and first and exact(cart))))
    return dict(starts=starts, forks=forks)


def evaluate(row, episodes, sham=False, spread=1):
    net = develop(row, spread)
    def support(sites):
        return [sum(set(pair) <= set(s) for s in sites.values())
                for pair in ((0,1), (2,3), (0,1,2,3))]
    record = dict(seed=row['seed'], direct=support(net.tissue.contacts),
                  local=support(net.sites), cold=exam(net))
    record['training_success'] = lifetime(net, row['seed'], episodes, sham=sham)
    record['trained'] = exam(net)
    return record


def summarize(rows, key='trained'):
    c = Counter()
    for row in rows:
        result = row[key]
        for arm, test in result['forks'].items():
            c[arm] += sum(test['exact'])
            c[arm+'_full'] += int(all(test['exact']))
        for start in result['starts']:
            for k in ('mistake','recovered','prevented','moved'):
                c[k] += int(start[k])
            c['lamp_first'] += int(start['actions'][0] == str(start['lamp']-1))
    return dict(c)


def save_rows(path, rows, **metadata):
    """Keep one record per anatomy for paired review."""
    lines = '[\n'+',\n'.join(map(json.dumps, rows))+'\n]'
    if metadata:
        lines = json.dumps(metadata)[:-1]+', "rows": '+lines+'}'
    path.write_text(lines+'\n', encoding='utf8')


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--start', type=int, default=237)
    parser.add_argument('--stop', type=int, default=245)
    parser.add_argument('--episodes', type=int, default=800)
    parser.add_argument('--sham', action='store_true')
    parser.add_argument('--spread', type=int, default=1)
    parser.add_argument('--name', default='first')
    args = parser.parse_args()
    rows = []
    for r in json.loads(PATHS.read_bytes()):
        if args.start <= r['seed'] < args.stop:
            row = evaluate(r, args.episodes, args.sham, args.spread)
            rows.append(row)
            print(row['seed'], [s['actions'] for s in row['trained']['starts']],
                  row['trained']['forks']['intact']['actions'], flush=True)
    ROOT.mkdir(exist_ok=True, parents=True)
    out = dict(goal=GOAL, config=vars(args), cold=summarize(rows,'cold'),
               trained=summarize(rows), rows=rows)
    print(out['trained'])
    save_rows(ROOT/(args.name+'.json'), **out)

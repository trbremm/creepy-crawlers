"""A tap ear schooled on a rolling body that also hears its own motor command (log 2026-12-13 19:20).

The field ear of sphero/tapear.py (one shared GRU rule per direction on the sphere, neighbours averaged, readout averaged)
with an efference copy: every point also receives the motor command as an arrow along the nose, cmd * (its nose component),
and cmd itself. Lessons: rolling lives cut from the whole Frankenbolt's body and sensor by sphero/rollear_world.cjs (own
pushes, knocks, some on the same tick; self gain, rumble and lift drawn per life) plus the stationary recordings of tapear.py.

   node sphero/rollear_world.cjs LIVES.jsonl 12600 500000              the school's lives (not kept in the repo)
   python sphero/rollear.py train ARM SEED LIVES.jsonl OUT.pt [STEPS] [place] [across]   ARM in copy, nocopy; place: points know where they sit;
                                                                        across: the own-push direction is taken out while a push lasts
   python sphero/rollear.py exam OUT.json MODEL.pt...                   at rest: the tapear.py exam, same seed
   python sphero/rollear.py export WEIGHTS.js FIXTURE.json LIVES.jsonl NAME=MODEL.pt...
"""
import json
import math
import sys
import time

import numpy as np
import torch
from torch import nn

import tapear as T

ARMS = ('copy', 'nocopy')


class RollEar(nn.Module):
    """tapear.Ear plus two inputs per point for the command (zero in arm nocopy) and, with place, two more that
    tell each point where it sits on the body: its nose component and the size of it"""

    def __init__(self, H=12, copy=True, place=False):
        super().__init__()
        self.H, self.copy, self.place, self.idle = H, copy, place, False
        self.cell = nn.GRUCell(3 + H + 2 + 2 * place, H)
        self.out = nn.Linear(H, 1)

    def forward(self, x, dt, dirs, cmd=None):
        B, S, _ = x.shape; N = len(dirs); H = self.H
        u = torch.asinh((x @ dirs.T) / 2)
        cos = dirs @ dirs.T
        W = torch.exp((cos - 1) / .3); W = W / W.sum(1, keepdim=True)         # neighbour mean, any density
        c = x.new_zeros(B, S) if cmd is None or not self.copy else cmd
        nose = dirs[:, 0]
        h = x.new_zeros(B, N, H); logits = []
        for k in range(S):
            m = torch.einsum('ij,bjh->bih', W, h)
            ck = c[:, k, None, None]
            parts = [u[:, k, :, None], u[:, k, :, None].abs(), (dt[:, k, None, None] / .1).expand(B, N, 1), m,
                     ck * nose[None, :, None], ck.expand(B, N, 1)]
            if self.place: parts += [nose[None, :, None].expand(B, N, 1), nose.abs()[None, :, None].expand(B, N, 1)]
            inp = torch.cat(parts, -1)
            h = self.cell(inp.reshape(B * N, -1), h.reshape(B * N, H)).view(B, N, H)
            logits.append(self.out(h).squeeze(-1).mean(1))
        return torch.stack(logits, 1)


TAIL = 1.4      # seconds a push is remembered (docs/frankenbolt/whole.js, option across)


def load_lives(path, across=False):
    """lives by level: each {'t', 'true_t', 'acc', 'cmd', 'taps', 'params': {'dt'}} in tapear's record form.
    across: as the animal with across='push', the direction its own push shakes (nose plus lift, which the animal finds
    by babbling) is taken out of the sensor for TAIL seconds after each push starts."""
    by = {}
    for line in open(path):
        e = json.loads(line); a = np.array(e['rows'])
        if across and e['pushes']:
            ax = np.array([1., 0., e['lift']]); ax /= np.linalg.norm(ax)
            age = np.min(np.where(a[:, None, 0] >= np.array(e['pushes'])[None], a[:, None, 0] - np.array(e['pushes'])[None], 9.), 1)
            v = a[:, 2:5] - np.median(a[a[:, 0] < 1, 2:5], 0)
            v[age < TAIL] -= np.outer(v[age < TAIL] @ ax, ax)
            a[:, 2:5] = v
        by.setdefault(round(e['d'], 3), []).append({'t': a[:, 0], 'true_t': a[:, 1], 'acc': a[:, 2:5], 'cmd': a[:, 5], 'taps': e['taps'],
                                                    'pushes': e['pushes'], 'params': {'dt': e['dt']}, 'self': e['self'], 'lift': e['lift'], 'd': e['d']})
    return by


def tensors(recs):
    S = max(len(r['t']) for r in recs); B = len(recs)
    X = np.zeros((B, S, 3), np.float32); D = np.zeros((B, S), np.float32); Y = np.zeros((B, S), np.float32)
    M = np.zeros((B, S), np.float32); C = np.zeros((B, S), np.float32)
    for i, r in enumerate(recs):
        x, dt, _ = T.own_units(r); n = len(x)
        X[i, :n] = x; D[i, :n] = dt; Y[i, :n] = T.target(r); M[i, :n] = 1
        X[i, n:] = x[-1]; D[i, n:] = dt[-1]
        if 'cmd' in r: C[i, :n] = r['cmd']
    return map(torch.tensor, (X, D, Y, M, C))


def train(arm, seed, lives, steps=3000, rolling=16, still=8, log=None, place=False):
    torch.manual_seed(seed); rng = np.random.default_rng(seed)
    ear = RollEar(copy=arm == 'copy', place=place); opt = torch.optim.Adam(ear.parameters(), lr=3e-3)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, steps)
    bce = nn.BCEWithLogitsLoss(reduction='none', pos_weight=torch.tensor(4.))
    levels = sorted(lives); losses = []; t0 = time.time()
    for step in range(steps):
        d = levels[rng.integers(len(levels))]; pool = lives[d]
        recs = [pool[i] for i in rng.integers(len(pool), size=rolling)]
        recs += [T.record(T.CLASSES[rng.integers(len(T.CLASSES))], d, rng) for _ in range(still)]
        X, D, Y, M, C = tensors(recs)
        n = 16 if step < steps // 4 else int(rng.choice(T.POINTS))
        out = ear(X, D, T.sphere(n, rng), C)
        loss = (bce(out, Y) * M).sum() / M.sum()
        opt.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_(ear.parameters(), 1.); opt.step(); sched.step()
        if step % 50 == 0 or step + 1 == steps:
            losses.append([step + 1, round(loss.item(), 4)])
            if log: print(arm, seed, step + 1, round(loss.item(), 4), f'{time.time() - t0:.0f}s', file=log, flush=True)
    return ear, losses


def load(path):
    ck = torch.load(path)
    if ck['arm'] in ARMS: ear = RollEar(copy=ck['arm'] == 'copy', place=ck.get('place', False))
    else: ear = T.Ear(idle=ck['arm'] == 'idle')
    ear.load_state_dict(ck['state']); ear.eval()
    return ck, ear


@torch.no_grad()
def pulses(ear, recs, n, rng):
    X, D, _, _, C = tensors(recs)
    P = torch.sigmoid(ear(X, D, T.sphere(n, rng), C) if isinstance(ear, RollEar) else ear(X, D, T.sphere(n, rng))).numpy()
    return [T.pulses_from_prob(r['t'], P[i, :len(r['t'])]) for i, r in enumerate(recs)]


def pairs(recs, pulse_lists):
    """the honest scores of the at-rest exam: knock pairs read right, and recordings that end in no false command"""
    goals = [T.rhythm(p) for p in pulse_lists]
    two = [g == r['goal'] for g, r in zip(goals, recs) if r['kind'] in ('quick', 'spaced')]
    none = [g == 'listen' for g, r in zip(goals, recs) if r['goal'] == 'listen']
    return {'pairs': round(float(np.mean(two)), 4), 'no_false_command': round(float(np.mean(none)), 4)}


def main():
    cmd = sys.argv[1]
    torch.set_num_threads(1)
    if cmd == 'train':
        arm, seed, lives, out = sys.argv[2], int(sys.argv[3]), sys.argv[4], sys.argv[5]
        steps = int(sys.argv[6]) if len(sys.argv) > 6 else 3000
        place, across = 'place' in sys.argv[7:], 'across' in sys.argv[7:]
        ear, losses = train(arm, seed, load_lives(lives, across), steps, log=sys.stdout, place=place)
        torch.save({'arm': arm, 'seed': seed, 'steps': steps, 'place': place, 'across': across, 'losses': losses, 'state': ear.state_dict()}, out)
    elif cmd == 'exam':
        out, paths = sys.argv[2], sys.argv[3:]
        sets = {lv: T.exam_set(lv) for lv in T.LEVELS}
        res = {'levels': list(T.LEVELS), 'points': list(T.POINTS), 'n_per_class': 40, 'exam_seed': 9000, 'models': []}
        for path in paths:
            ck, ear = load(path)
            m = {'arm': ck['arm'], 'seed': ck['seed'], 'path': path, 'scores': {}}
            for n in T.POINTS:
                m['scores'][str(n)] = {}
                for lv, s in sets.items():
                    pl = pulses(ear, s, n, np.random.default_rng(700 + n))
                    m['scores'][str(n)][str(lv)] = {**T.summarize(s, pl), **pairs(s, pl)}
            res['models'].append(m)
            print(ck['arm'], ck['seed'], 'pairs', [m['scores']['16'][str(lv)]['pairs'] for lv in T.LEVELS],
                  'no false', [m['scores']['16'][str(lv)]['no_false_command'] for lv in T.LEVELS], flush=True)
        json.dump(res, open(out, 'x'), indent=1)
    elif cmd == 'export':
        out_js, fixture, lives, pairs_ = sys.argv[2], sys.argv[3], sys.argv[4], [a.split('=', 1) for a in sys.argv[5:]]
        by = load_lives(lives); recs = [by[d][0] for d in (0., .25, 1.) if d in by]
        weights, fx = {}, {'recordings': [{'d': r['d'], 'rows': [{'t': float(t), 'x': float(a[0]), 'y': float(a[1]), 'z': float(a[2]), 'cmd': float(c)}
                                                               for t, a, c in zip(r['t'], r['acc'], r['cmd'])]} for r in recs], 'ears': {}}
        for name, path in pairs_:
            ck, ear = load(path); st = ck['state']
            weights[name] = {'arm': ck['arm'], 'seed': ck['seed'], 'steps': ck['steps'], 'H': ear.H,
                             'wih': st['cell.weight_ih'].tolist(), 'whh': st['cell.weight_hh'].tolist(),
                             'bih': st['cell.bias_ih'].tolist(), 'bhh': st['cell.bias_hh'].tolist(),
                             'wout': st['out.weight'][0].tolist(), 'bout': float(st['out.bias'][0])}
            fx['ears'][name] = []
            for n in (8, 16, 48):
                dirs = T.sphere(n, np.random.default_rng(900 + n))
                for r in recs:
                    X, D, _, _, C = tensors([r])
                    with torch.no_grad(): p = torch.sigmoid(ear(X, D, dirs, C))[0].tolist()
                    fx['ears'][name].append({'points': n, 'dirs': dirs.tolist(), 'p': [round(v, 7) for v in p]})
        with open(out_js, 'w') as f:
            f.write('// Tap ears schooled on a rolling body with an efference copy (generated by `python sphero/rollear.py export`).\n')
            f.write('globalThis.RollEarWeights = ' + json.dumps(weights, separators=(',', ':')) + ';\n')
            f.write("if (typeof module !== 'undefined') module.exports = globalThis.RollEarWeights;\n")
        json.dump(fx, open(fixture, 'w'), separators=(',', ':'))


if __name__ == '__main__':
    main()

"""Offline interventions on the existing Growing volume. No feedback from scores."""
from copy import deepcopy
import json
import numpy as np
import torch
from .somatic_buds import Growing, Unary, anatomy, births, SEED


def isolate(h, sham=False):
    z = deepcopy(h)
    # First bud only. Move both outer endpoints onto unused nodes.
    edges = z.end[0, z.n:z.n+2]
    if not sham:
        edges[0, 0], edges[1, 1] = 49, 50
    z.refresh()
    return z


def separation(h):
    trials = []
    for axis in torch.eye(2):
        z = deepcopy(h)
        z.cold()
        trace = []
        for t in range(32):
            z.wave(axis * (0.1 if t < 3 else 0))
            trace.append(z.strain.flatten())
        trials.append(torch.stack(trace))
    return (trials[0]-trials[1]).reshape(2, -1).norm(dim=1).tolist()


def spare(h):
    columns = []
    for axis in torch.eye(2):
        responses = []
        for sign in (-1, 1):
            z = deepcopy(h)
            trace = []
            for t in range(32):
                z.wave(axis * (sign * .01 * np.cos((t+1)*np.pi/8)))
                trace.append(z.x[0, :z.n].clone())
            responses.append(torch.cat(trace))
        columns.append((responses[1]-responses[0]) / .02)
    return torch.linalg.svdvals(torch.stack(columns)).tolist()


def decay(h, wave):
    z = deepcopy(h)
    rows = []
    for level in (1., .5, .25, 0.):
        for i in range(128):
            z.wave(level * wave[i % 32])
            if i == 63:
                values = []
            if i >= 64:
                e = (z.x**2 + z.v**2)[0]
                values.append([e[:z.n].sum().item(), e[z.n:].sum().item()])
        rows.append(np.mean(values, axis=0).tolist())
    return rows


def drive(name):
    t = np.arange(32)*2*np.pi/32
    rng = np.random.default_rng(225)
    for level in (.025, .05, .1, .2):
        for _ in range(8):
            phase = rng.uniform(0, 2*np.pi) if name == 'scrambled' else 0
            x = np.cos(2*t)
            y = np.cos(4*t+phase)
            if name == 'repeat':
                x, y = np.sqrt(2)*x, 0*y
            yield level, torch.tensor(level*np.stack([x,y],1), dtype=torch.float32)


def interrupt(h, block):
    """Warm the pair, cut for 128 ticks, then restore its original endpoints."""
    warm = deepcopy(h)
    for i in range(128):
        warm.wave(block[i % 32])
    out = {}
    for mode in ('sham', 'cut', 'cold', 'silent'):
        z = isolate(warm, mode != 'cut')
        if mode == 'cold':
            z.cold()
        rows = []
        for i in range(256):
            if i == 128:
                z.end.copy_(warm.end)
                z.refresh()
            z.wave(block[i % 32] * (0 if mode == 'silent' else .25))
            e = (z.x**2 + z.v**2)[0]
            rows.append([e[:z.n].sum().item(), e[z.n:].sum().item()])
        out[mode] = np.mean(np.reshape(rows, (4,64,2)), axis=1).tolist()
    return out


def trial(name, swap):
    K, F, _, _ = anatomy()
    c = Unary(F)
    length, bend = births(c)
    assert np.allclose(F@F.T, 11*np.eye(2))
    h = Growing(c, K, F, SEED, length[:1,0], bend[:1,0], ['tissue'])
    naive = deepcopy(h)
    fixed = deepcopy(h)
    fixed.tissue.zero_()
    result = dict(name=name, swap=swap, lengths=h.lengths.tolist(), blocks=[])
    for level, block in drive(name):
        if swap:
            block = block.flip(1)
        assert np.isclose(float((block@h.F).square().sum()), 352*level**2)
        for force in block:
            for z in (h, fixed):
                z.wave(force)
                z.breathe()
                z.learn(torch.tensor([.1]))
            if h.count.item() and 'tick' not in result:
                assert fixed.count.item() == 0
                # Learning leaves wave coordinates unchanged. The fixed twin retains pre-birth topology.
                assert torch.equal(h.v, fixed.v)
                assert torch.equal(h.x, fixed.x)
                states = dict(intact=h, cut=isolate(h), sham=isolate(h, True),
                              naive=naive, fixed=fixed)
                result.update(tick=h.t, level=level, site=h.parents[0,0].item(),
                              singular=spare(fixed), interruption=interrupt(h, block),
                              separation={k: separation(v) for k,v in states.items()},
                              descent={k: decay(v, block) for k,v in states.items()})
                assert result['descent']['sham'] == result['descent']['intact']
                assert result['descent']['cut'] == result['descent']['fixed']
        result['blocks'].append([level, float((block@h.F).square().sum()),
                                 h.peak.item(), h.count.item()])
    assert not fixed.count.item()
    return result


if __name__ == '__main__':
    torch.set_num_threads(1)
    with torch.no_grad():
        print(json.dumps([trial(n,s) for s in (False, True) for n in ('repeat','distributed','scrambled')],
                         indent=2, allow_nan=False))

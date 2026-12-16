"""Offline genome extension in the rolling twin."""
from pathlib import Path
import json
import numpy as np
import torch
from mendel.tips import Compiler
from volumes.tips import Buds
from .opponent import Body, anatomy, inputs, save, describe

GOAL = "Let's do that. Let Frankenbolt discover for himself when and where to grow his genome from the middle out, without us telling either end what its role should be. Run it."
MODES = ['live', 'swap', 'quiet', 'blocked', 'silent', 'linear']
CHILD = ['inherited', 'misplaced', 'silent', 'linear']


def episode(body, tissue, seed, blocks, growing):
    rng = np.random.default_rng(seed+11)
    order = rng.permutation([0, 1]*(blocks//2))
    n = len(tissue.modes)
    body.call(reset=n)
    log, trace = [], []
    for b, wave in enumerate(inputs(seed, blocks, not growing)):
        wave[:, 1] *= 1-2*order[b]
        restrained = [m != 'quiet' and i%2 == int(order[b]) for i, m in enumerate(tissue.modes)]
        for t, force in enumerate(torch.tensor(wave, dtype=torch.float32)):
            tissue.excite(force)
            tissue.breathe()
            pull = tissue.port(tissue.rest, body.drive).tolist()
            reply = body.call(pull=pull, hold=restrained if 32 <= t < 37 else [False]*n)
            dose = torch.tensor([r[0] for r in reply])
            if dose.max() > 0:
                for i, address, site, load in tissue.yield_local(dose, growing):
                    log.append([42*b+t, i, address, site, load])
            if (b == 0 and t in (0, 32, 34)) or (t == 41 and b == blocks-1):
                trace.append(dict(step=42*b+t, force=force.tolist(), pull=pull, body=reply,
                                  transcript=tissue.rna.sum(1).tolist(), bend=tissue.rest.flatten(1).norm(dim=1).tolist()))
    return log, trace


def probe(body, tissue, seed):
    n = len(tissue.modes)
    rows = {k: [] for k in tissue.modes[::2]}
    for base in inputs(seed+5201, 4, True):
        for sign in [1, -1]:
            force = base.copy()
            force[:, 1] *= sign
            tissue.reset()
            body.call(reset=n)
            for x in torch.tensor(force[:32], dtype=torch.float32):
                tissue.excite(x)
                reply = body.call(pull=tissue.port(tissue.rest, body.drive).tolist(), hold=[False]*n)
            dist = [float(1000*np.hypot(r[4]-50, r[5]-50)) for r in reply]
            for i in range(0, n, 2):
                rows[tissue.modes[i]].append(dist[i:i+2])
    return rows


@torch.no_grad()
def trial(seed, inherited=None):
    K, F, _, signature = anatomy()
    c = Compiler(F)
    body = Body(c.board)
    try:
        if inherited is None:
            tips = np.random.default_rng(seed+30).choice(sorted(c.allowed), 2, replace=False).tolist()
            modes = [m for m in MODES for _ in range(2)]
            arms = [[[a] for a in (tips[::-1] if m == 'swap' else tips)] for m in modes]
            h = Buds(c, K, F, seed, modes, arms)
            events, trace = episode(body, h, seed, 24, True)
            rows = probe(body, h, seed)
            for j in (0, 1):
                assert arms[j] == arms[j+2][::-1]
                assert torch.equal(h.rest[j], h.rest[j+2])
                assert sorted((t,-a,s,l) for t,i,a,s,l in events if i==j) == sorted(
                    (t,a,s,l) for t,i,a,s,l in events if i==j+2)
            assert rows['live'] == rows['swap'] and rows['silent'] == rows['blocked']
            inherited = [c.card(a) for a in arms[:2]]
            parent = dict(seed=seed, signature=signature, modes=modes, events=events, trace=trace,
                          arms=arms, seams=[c.compile(a)[1] for a in arms], cards=inherited,
                          outcomes=rows, summary=describe(rows))
        else:
            parent = None
        # Fresh tissue and body, only the validated written strand crosses.
        modes = [m for m in CHILD for _ in range(2)]
        h = Buds(c, K, F, seed+900, modes, [c.read(card) for _ in CHILD for card in inherited])
        _, trace = episode(body, h, seed+900, 8, False)
        rows = probe(body, h, seed+900)
        return parent, dict(outcomes=rows, summary=describe(rows), trace=trace)
    finally:
        body.close()


def grow(request, folder):
    if request != GOAL:
        raise ValueError(GOAL)
    torch.set_num_threads(1)
    path = Path(folder)
    path.mkdir(exist_ok=False, parents=True)
    save(path/'request.json', dict(request=request, operation='pandora/tips.py',
         additional="And dna dynamics, rna transcripts, loops, seams", hardware=False))
    for seed in range(1701, 1713):
        parent, child = trial(seed)
        save(path/f'{seed}.json', dict(parent=parent, child=child))
        print(seed, parent['arms'][:2], child['summary']['inherited']['mm'], flush=True)
    return dict(pairs=12)


def verify(folder):
    torch.set_num_threads(1)
    for seed in range(1701, 1713):
        data = json.loads((Path(folder)/f'{seed}.json').read_bytes())
        p = data['parent']
        assert describe(p['outcomes']) == p['summary']
        _, child = trial(seed, p['cards'])
        assert data['child'] == child
        if seed == 1701:
            parent, _ = trial(seed)
            assert json.loads(json.dumps(parent)) == p
    return dict(restarted_pairs=12, full_replays=1)


"""Run physical movement and the replay-only forks at held checkpoints."""
from pathlib import Path
import json
import random
import sys
from pandora.seebug_look import fork, genome, run, digest, summary, SEEDS


def grid(seed, sham):
    rows = []
    for j in range(32):
        rng = random.Random(f'arb352-{seed}-{j}')
        m = j & 1
        for conflict in (0, 1):
            truth = m ^ (conflict & ((j >> 1) & 1))
            side = (j >> 2) & 1 if sham else truth
            start = [rng.uniform(-.002, .002) for _ in range(8)]
            marks = [[14.85, (2*(m ^ conflict)-1)*rng.uniform(1.50, 1.63)],
                     [15.01, (2*side-1)*rng.uniform(.30, .34)]]
            for fee in (.05, .6):
                rows.append(dict(layout=j, stream=[0,4,4] if m else [0,6,6],
                                 memory=m, conflict=conflict, truth=truth, side=side,
                                 start=start, markers=marks, fee=fee))
    random.Random(f'order352-{seed}').shuffle(rows)
    return rows


def examine(root, seed):
    body, _ = fork()
    board = genome.grow(genome.write(body['gene'], seed, .1, True))
    for n in (128, 512):
        saved = json.loads((root / f'{seed}-{n}.json').read_bytes())
        out = []
        for i, state in enumerate(saved):
            cases = grid(seed, bool(i))
            jobs = dict(live={})
            if n == 512:
                jobs.update(deaf=dict(cut='late'), opposite={})
            results = {}
            for name, options in jobs.items():
                sample = cases
                if name == 'opposite':
                    # Force the other action opportunity for evaluation only.
                    options = dict(forced=[not r['look'] for r in results['live']])
                if name == 'deaf':
                    ids = [j for j, r in enumerate(results['live']) if r['look']]
                    sample = [cases[j] for j in ids]
                rows = run(body, board, [dict(cases=sample, saved=state, **options)])[0]['rows']
                if name == 'deaf':
                    full = results['live'].copy()
                    for j, r in zip(ids, rows, strict=True):
                        for key in ('delivered', 'head', 'second'):
                            assert r['step'][key] == full[j]['step'][key]
                        full[j] = r
                    rows = full
                results[name] = rows
            replay = run(body, board, [dict(cases=cases[:4], saved=state)])[0]['rows']
            assert replay == results['live'][:4]
            record = dict(scores={k: summary(v, cases) for k,v in results.items()},
                          restart=digest(replay), first=[r['start'] for r in results['live']],
                          eyes=[digest(r['eye']) for r in results['live']],
                          trials=[[[int(r['look']), r['report'], r['loss']] for r in rows]
                                  for rows in results.values()])
            out.append(record)
            print(seed,n,i,record['scores'],flush=True)
        assert out[0]['eyes'] == out[1]['eyes']
        (root / f'live-{seed}-{n}.json').write_text(json.dumps(out, allow_nan=False))


if __name__ == '__main__':
    for s in SEEDS:
        examine(Path(sys.argv[1]), s)

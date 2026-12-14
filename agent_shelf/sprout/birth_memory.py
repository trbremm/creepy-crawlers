"""Frozen Sprout. Does the winning speaker help choose future lessons?"""
import argparse
import json
import numpy as np
import torch
from development import Body, ROOT, VOCAB, V, birth, prepare, check, teach

OUT = ROOT / "birth_memory.json"


def translation(step, shift):
    table = np.arange(V)
    start = 6 + step * 8
    table[start:start+8] = start + (np.arange(8) + shift) % 8
    return table


def select(rows, pointer, coins):
    # The lesson port sees two batches of corrections, no deployment site.
    streams = [rows[rows[:, 0] == s] for s in (0, 1)]
    a, b = [h[np.lexsort((h[:, 5], h[:, 9]))] for h in streams]
    assert np.array_equal(a[:, [5, 9]], b[:, [5, 9]])
    assert (a[:, 6] != b[:, 6]).all()
    repeat = [int((h[:6, 6] == h[6:, 6]).sum()) for h in (a, b)]
    return dict(inherit=streams[pointer], swap=streams[1-pointer],
                recent=streams[np.argmax(repeat)], random=np.where(coins, a, b),
                latest=rows[rows[:, 9] == rows[:, 9].max()])


def replay(body, g, i, steady):
    # Speaker twins share the same future scenes, order, and random draws.
    seed = 126000 + i % 4
    w = prepare(body, seed, i, 1, True, True)
    tick, site, _ = birth(g, w)
    s, q, t, branch = site
    assert tick == 2 and tuple(site[:3]) == w['addr']
    h = w['stages'][-1][0].copy()
    h = h[(h[:, 9] > tick) & (h[:, 1] == q) & (h[:, 2] == t)]
    rng = np.random.default_rng(seed + 500)
    old_shift = (w['trans'][w['taught'][0]] - w['taught'][0]) % 8
    shifts = rng.permutation([k for k in range(1, 8) if k != old_shift])
    maps = [translation(t, k) for k in shifts[:3]]
    for r in h:
        who = int(r[0])
        if not steady and who != s and r[9] == tick + 2:
            who = 2
        r[6] = maps[who][int(r[5])]
    w['trans'] = maps[s]
    coins = rng.integers(2, size=(12, 1)).astype(bool)
    choices = select(h, s, coins)
    reverse = select(h[::-1], s, coins)
    baseline, n = teach(g, (tick+2, site, h))
    assert n == 12
    scores = {}
    for name, rows in choices.items():
        assert sorted(rows.tolist()) == sorted(reverse[name].tolist())
        assert sorted(rows[:, 5]) == sorted(list(w['taught']) * 2)
        # Same normalized association as development.teach after admission.
        matrix = np.zeros((V, V), np.float32)
        chosen = rows.astype(int)
        np.add.at(matrix, (chosen[:, 3+branch], chosen[:, 6]), 1.)
        matrix *= 24 / np.maximum(1, matrix.sum(1, keepdims=True))
        graft = site, g[13:15] > 0, matrix
        if name == 'latest':
            assert np.array_equal(matrix, baseline[2])
        result = check(body, w, graft)
        rival = check(body, dict(w, trans=maps[1-s]), graft)
        scores[name] = dict(own=int((rows[:, 0] == s).sum()),
                            correct=result['correct'], total=result['total'],
                            other_first=rival['correct'], changed=result['changed'])
    return dict(address=i, site=site, birth_round=tick+1, stable_rival=steady,
                future=h, scores=scores)


def run():
    g = next(np.array(r['genome']) for r in json.loads(
        (ROOT/'development.json').read_text()) if r['seed'] == 47)
    records = []
    for seed in (11, 29, 47):
        body = Body(seed)
        for steady in (False, True):
            cases = [replay(body, g, i, steady) for i in range(8)]
            if steady:
                for a, b in zip(cases[:4], cases[4:]):
                    assert np.array_equal(a['future'], b['future'])
            records.extend(dict(body=seed, **c) for c in cases)
            print(seed, 'steady' if steady else 'rotating', flush=True)
            for name in cases[0]['scores']:
                print(name, {k:sum(c['scores'][name][k] for c in cases)
                             for k in cases[0]['scores'][name]}, flush=True)
    data = json.dumps(records, default=lambda x:x.tolist(), indent=1)
    if OUT.exists():
        assert json.loads(OUT.read_text()) == json.loads(data)
    else:
        with OUT.open('x') as f:
            f.write(data + '\n')


def watch(seed, i):
    case = next(c for c in json.loads(OUT.read_text())
                if c['body']==seed and c['address']==i and c['stable_rival'])
    print('birth speaker, query, step, branch', case['site'])
    word = case['future'][0][5]
    for r in case['future']:
        if r[5] == word:
            print('round', int(r[9])+1, 'speaker', int(r[0]),
                  VOCAB[int(word)], '->', VOCAB[int(r[6])])
    for name, result in case['scores'].items():
        print(name, result)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--watch', nargs=2, type=int, metavar=('BODY','ADDRESS'))
    args = parser.parse_args()
    torch.set_num_threads(1)
    with torch.no_grad():
        if args.watch:
            watch(*args.watch)
        else:
            run()

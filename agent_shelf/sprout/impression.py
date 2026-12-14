"""One local learning episode per Sprout birth. No model or site fitting."""
import argparse
import json
from itertools import product
import numpy as np
import torch
from birth_memory import translation
from development import ROOT, V, VOCAB, Body, birth, prepare, check

FILE = ROOT / 'impression.json'
SEEDS = {11: 13211, 29: 13229, 47: 13247}


class Sensor:
    """Fixed random mixing. Only the resulting vector reaches the learner."""
    def __init__(self, body, seed):
        emb = body.branches[0].word.weight.detach().numpy()
        axis = emb[VOCAB.index('last')] - emb[VOCAB.index('first')]
        self.axis = axis / np.linalg.norm(axis)
        self.mix = np.random.default_rng(seed).normal(
            size=(2 + len(axis) + 2*V + 2, 64)) / 8

    def read(self, speaker, query, incidental, heads, join):
        votes = np.eye(V)[np.asarray(heads, int)].ravel()
        raw = np.r_[2*speaker-1, incidental, (2*query-1)*self.axis, votes, join]
        return raw @ self.mix


def learn(x, success):
    # Accumulate positive and negative traces. No site or cue labels.
    return (2*success-1) @ x / len(x)


def choose(memory, offers, w):
    # Rank-one similarity. Both operands use the same learned direction.
    return ((offers @ w) * (memory @ w)).argmax(axis=1)


def experiment(body, sensor, genome, seed, i):
    rng = np.random.default_rng(seed*100+i)
    world = prepare(body, 132000+i, i, 1, True, True)
    tick, site, hist = birth(genome, world)
    s, q, t, branch = site
    assert tuple(site[:3]) == world['addr'] and tick == 2
    local = hist[(hist[:, :3] == site[:3]).all(1) & (hist[:, 9] == tick)]
    assert len(local) == 6

    def imprint(u, v):
        return np.mean([sensor.read(u, v, 2*s-1, r[3:5], r[7:9])
                        for r in local], axis=0)

    memory = imprint(s, q)
    edits = [imprint(1-s, q), imprint(s, 1-q)]
    base = 6 + 8*t
    old = (world['trans'][base]-base) % 8
    shifts = rng.permutation([k for k in range(1, 8) if k != old])
    maps = [translation(t, k) for k in shifts[:2]]
    practice = sorted(set(range(base, base+8)) - set(world['taught']))

    def observe(u, v, sign, word, clean):
        _, gold, pred, heads, join, _ = body.pool['lesson', v]
        mask = gold[:, t] == word
        if clean:
            mask &= (gold == pred).all(1)
        j = rng.choice(np.flatnonzero(mask))
        return sensor.read(u, v, sign, heads[j, t], join[j, t]), heads[j, t, branch]

    # Forced exploration. Each source offers a fixed dialect. The environment
    # accepts a dialect according to either speaker or first/last context.
    x, attempts = [], []
    for u, v, k in product(range(2), range(2), range(8)):
        word = practice[k % 2]
        sign = (2*u-1) * (1 if k < 5 else -1)
        x.append(observe(u, v, sign, word, False)[0])
        attempts.append([u, v, word, maps[u][word]])
    x = np.array(x)
    scramble = rng.permutation(len(x))

    # Each offer matches exactly one birth cue. Randomize left/right order.
    words = rng.permutation(np.tile(world['taught'], 2))
    cues, records = [], []
    for word in words:
        pair, rows = [], []
        for u in rng.permutation(2):
            v = 1-q if u == s else q
            a, head = observe(u, v, 1-2*u, word, True)
            pair.append(a)
            rows.append([u, v, word, head, maps[u][word]])
        cues.append(pair)
        records.append(rows)
    cues, records = np.array(cues), np.array(records)
    cache = {}

    def evaluate(selected):
        # #126 association rule, then actual free generation on offsets 6,7.
        matrix = np.zeros((V, V), np.float32)
        np.add.at(matrix, (selected[:, 3], selected[:, 4]), 1.)
        matrix *= 24 / np.maximum(1, matrix.sum(1, keepdims=True))
        key = matrix.tobytes()
        if key not in cache:
            graft = site, genome[13:15] > 0, matrix
            scores = [check(body, dict(world, trans=m), graft) for m in maps]
            assert all(r['total'] == 156 for r in scores)
            cache[key] = ([r['correct'] for r in scores], scores[0]['changed'])
        return cache[key]

    trials = {}
    for axis, name in enumerate(('speaker', 'query')):
        success = []
        for u, v, word, reply in attempts:
            # The required translation changes with the scene in query worlds.
            wanted = s if axis == 0 else (u if v == q else 1-u)
            success.append(int(reply == maps[wanted][word]))
        success = np.array(success)
        assert np.array_equal(success, np.array(attempts)[:, axis] == site[axis])
        w = learn(x, success)
        shuffled = learn(x, success[scramble])
        decisions = dict(raw=(cues @ memory).argmax(1),
                         absolute=(cues @ w).argmax(1),
                         shuffled=choose(memory, cues, shuffled),
                         learned=choose(memory, cues, w),
                         flip_s=choose(edits[0], cues, w),
                         flip_q=choose(edits[1], cues, w))
        results = {}
        for label, picks in decisions.items():
            selected = records[np.arange(len(words)), picks]
            exact, changed = evaluate(selected)
            wanted = s if axis == 0 else 1-s
            # Clean offers have host prediction == offered word. Change only
            # the input row of the association, keeping the destination fixed.
            host = selected.copy()
            host[:, 3] = selected[:, 2]
            aligned, host_changed = evaluate(host)
            results[label] = dict(host_correct=aligned[wanted], host_rival=aligned[1-wanted],
                                  host_changed=host_changed, aligned=(selected[:, 2]==selected[:, 3]).sum(),
                                  accepted=(selected[:, axis] == site[axis]).sum(),
                                  choices=picks, correct=exact[wanted],
                                  rival=exact[1-wanted], changed=changed,
                                  reversed=(picks != decisions['learned']).sum())
        trials[name] = dict(success=success, weights=w, scores=results)
    return dict(seed=seed, address=i, site=site, memory=memory, edits=edits,
                practice=attempts, x=x, shuffle=scramble, offers=cues,
                records=records, trials=trials)


def verify(case):
    offers = np.array(case['offers'])
    for trial in case['trials'].values():
        w = np.array(trial['weights'])
        assert np.allclose(w, learn(np.array(case['x']), np.array(trial['success'])))
        for key, mem in zip(('learned','flip_s','flip_q'), [case['memory'], *case['edits']]):
            picks = choose(np.array(mem), offers, w)
            assert np.array_equal(picks, trial['scores'][key]['choices'])


def report(cases):
    for case in cases:
        verify(case)
    for name in ('speaker', 'query'):
        for method in cases[0]['trials'][name]['scores']:
            rows = [c['trials'][name]['scores'][method] for c in cases]
            print(name, method, *[sum(r[k] for r in rows) for k in
                                  ('accepted','correct','rival','changed','reversed','host_correct','host_rival')])


def watch(cases, body, address):
    c = next(c for c in cases if c['body']==body and c['address']==address)
    print('site', c['site'])
    for name, trial in c['trials'].items():
        print('reward depends on', name)
        for key in ('learned','flip_s','flip_q','absolute','raw'):
            r = trial['scores'][key]
            s, q, src, head, dst = c['records'][0][r['choices'][0]]
            print(key, 'speaker', s, ('first','last')[q], VOCAB[src], '->',
                  VOCAB[dst], '| branch wrote under', VOCAB[head],
                  '| exact', r['correct'], 'rival', r['rival'],
                  '| host word', r['host_correct'], 'host rival', r['host_rival'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--train', type=str, metavar='NEW_JSON')
    parser.add_argument('--watch', nargs=2, type=int, metavar=('BODY','ADDRESS'))
    args = parser.parse_args()
    torch.set_num_threads(1)
    if args.train:
        g = next(np.array(r['genome']) for r in json.loads(
            (ROOT/'development.json').read_text()) if r['seed'] == 47)
        cases = []
        with torch.no_grad():
            for body_id, seed in SEEDS.items():
                body = Body(body_id)
                sensor = Sensor(body, seed)
                group = [dict(body=body_id, **experiment(body, sensor, g, seed, i))
                         for i in range(8)]
                cases.extend(group)
                print(body_id, flush=True)
                report(group)
        with open(args.train, 'x') as out:
            json.dump(cases, out, default=lambda a:a.tolist())
    else:
        cases = json.loads(FILE.read_text())
    if args.watch:
        watch(cases, *args.watch)
    else:
        report(cases)

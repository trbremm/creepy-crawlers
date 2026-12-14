"""Sprout #138. Run from this directory. No newborn calibration."""
import argparse
import json
import numpy as np
import torch
from impression import Sensor, SEEDS, FILE, verify, choose
from development import Body, ROOT, V, VOCAB, prepare, birth, check
from birth_memory import translation


def store(keys, values):
    # Average co-activity per active key. Both uses have one-hot keys.
    return (keys.T @ values) / np.maximum(1, keys.sum(0)[:, None])


def quartet(body, sensor, genome, seed, parents):
    t, parity = seed % 2, (seed // 2) % 2
    worlds, sites, events = [], [], []
    for i in range(4):
        world = prepare(body, seed, 2*i+t, 1, True, True)
        tick, site, hist = birth(genome, world)
        s, q, step, branch = site
        assert tick == 2 and tuple(site[:3]) == world['addr']
        local = hist[(hist[:, :3] == site[:3]).all(1) & (hist[:, 9] == tick)]
        assert len(local) == 6
        events.append([sensor.read(s, q, 2*s-1, r[3:5], r[7:9]) for r in local])
        worlds.append(world)
        sites.append(site)
    memories = np.vstack([store(np.ones((6, 1)), x) for x in events])
    assert all(np.array_equal(w['taught'], world['taught']) for w in worlds)
    rng = np.random.default_rng(seed)
    base = 6+8*t
    old = (world['trans'][base]-base) % 8
    shifts = rng.permutation([k for k in range(1, 8) if k != old])[:2]
    maps = [translation(t, k) for k in shifts]
    offers, rows = [], []
    for word in rng.permutation(np.tile(world['taught'], 2)):
        pair, record = [], []
        for u in rng.permutation(2):
            v = u ^ parity
            _, gold, pred, heads, mix, _ = body.pool['lesson', v]
            j = rng.choice(np.flatnonzero((gold[:, t] == word) & (gold == pred).all(1)))
            pair.append(sensor.read(u, v, 1-2*u, heads[j,t], mix[j,t]))
            record.append([u, v, pred[j,t], *heads[j,t], maps[u][word]])
        offers.append(pair)
        rows.append(record)
    offers, rows = np.array(offers), np.array(rows)
    trials = {}
    for axis, (cue, w) in enumerate(parents.items()):
        # No site, outcome, word label or candidate identity enters choose.
        picks = np.array([choose(m, offers, w) for m in memories])
        for i, m in enumerate(memories):
            assert np.array_equal(picks[i], 1-choose(m, offers[:,::-1], w))
            assert np.array_equal(picks[i], choose(m, offers, -w))
        absolute = (offers @ w).argmax(1)
        raw = np.array([(offers @ m).argmax(1) for m in memories])
        flip = 2 >> axis
        methods = dict(inherited=picks, swap=picks[np.arange(4)^flip],
                       incidental_swap=picks[np.arange(4)^(3^flip)],
                       common=np.tile(picks[0], (4,1)),
                       absolute=np.tile(absolute, (4,1)), raw=raw)
        trials[cue] = dict(weights=w, birth=memories@w, offer=offers@w,
                           choices=methods, writes=[])
    # Only after both sets of admissions are final, build the association.
    eye = np.eye(V, dtype=np.float32)
    for i, (site, world) in enumerate(zip(sites, worlds)):
        cache = {}
        def read(matrix):
            key = matrix.tobytes()
            if key not in cache:
                graft = site, genome[13:15]>0, matrix
                scores = [check(body, dict(world, trans=m), graft) for m in maps]
                assert all(r['total']==156 and r['changed']==0 for r in scores)
                cache[key] = [r['correct'] for r in scores]
            return cache[key]
        for axis, trial in enumerate(trials.values()):
            wanted = site[axis] ^ (parity if axis else 0)
            selected = rows[np.arange(12), trial['choices']['inherited'][i]]
            record = dict(wanted=wanted, blank=read(np.zeros((V,V),np.float32)))
            for name, col in [('branch',3+site[3]), ('host',2)]:
                keys, values = selected[:,col], selected[:,5]
                matrix = 24 * store(eye[keys], eye[values])
                record[name] = dict(keys=keys, values=values, aligned=(keys==selected[:,2]).sum(),
                                    cells=[[a,b,matrix[a,b]] for a,b in zip(*matrix.nonzero())],
                                    exact=read(matrix))
            trial['writes'].append(record)
    return dict(seed=seed, sites=sites, shifts=shifts, events=events, memories=memories,
                offers=offers, rows=rows, trials=trials)


def report(cases):
    for axis, name in enumerate(('speaker','query')):
        sums = {}
        for c in cases:
            r = c['trials'][name]
            rows, sites = np.array(c['rows']), np.array(c['sites'])
            m, x, w = map(np.array, (c['memories'], c['offers'], r['weights']))
            assert np.allclose(m, np.mean(c['events'],1))
            assert np.array_equal([choose(a,x,w) for a in m], r['choices']['inherited'])
            for label, p in r['choices'].items():
                selected = rows[np.arange(12),p,axis]
                ok = selected == sites[:,axis,None]
                pair = lambda mask: (selected[:,0]!=selected[np.arange(4)^mask,0]).sum()//2
                both = (ok[:,0] & ok[np.arange(4)^(2>>axis),0]).sum()//2
                data = np.array([ok[:,0].sum(),both,pair(2>>axis),pair(1<<axis),ok.sum()])
                sums[label] = sums.get(label,0)+data
            for b in r['writes']:
                for k in ('blank','branch','host'):
                    j = b['wanted']
                    z = b[k] if k=='blank' else b[k]['exact']
                    sums[k] = sums.get(k,0)+np.array([z[j],z[1-j],0 if k=='blank' else b[k]['aligned']])
        print(name, 'first /48, both /24, relevant splits /24, irrelevant splits /24, all /576')
        print('readout: exact /7488, rival /7488, aligned /576')
        for k,v in sums.items():
            print(k,*v)


def watch(c):
    print(c['body'], c['seed'], 'offers [speaker query host head0 head1 reply]',c['rows'][0])
    for name,r in c['trials'].items():
        print(name, 'offer projections',r['offer'][0])
        for i, b in enumerate(r['writes']):
            p = r['choices']['inherited'][i][0]
            print(c['sites'][i], round(r['birth'][i],4), 'picked',p,
                  'wanted speaker', b['wanted'], 'wrote', VOCAB[b['branch']['keys'][0]],
                  '->',VOCAB[b['branch']['values'][0]],'exact by dialect',
                  b['branch']['exact'], 'host',b['host']['exact'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run', metavar='NEW_JSON')
    parser.add_argument('--watch', nargs=2, type=int, metavar=('BODY','SEED'))
    args = parser.parse_args()
    if args.run:
        torch.set_num_threads(1)
        genome = next(np.array(r['genome']) for r in json.loads(
            (ROOT/'development.json').read_text()) if r['seed']==47)
        cases = []
        with torch.no_grad():
            for n, mix in SEEDS.items():
                parent = next(c for c in json.loads(FILE.read_text())
                              if c['body']==n and c['address']==0)
                verify(parent)
                parents = {k:np.array(parent['trials'][k]['weights']) for k in ('speaker','query')}
                body = Body(n)
                for seed in range(138000,138004):
                    cases.append(dict(body=n, **quartet(body,Sensor(body,mix),genome,seed,parents)))
                print(n,flush=True)
        with open(args.run,'x') as out:
            json.dump(cases,out,default=lambda a:a.tolist())
    else:
        cases = json.loads((ROOT/'twins.json').read_text())
    if args.watch:
        watch(next(c for c in cases if [c['body'],c['seed']]==args.watch))
    else:
        report(cases)

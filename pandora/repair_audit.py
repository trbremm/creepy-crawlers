"""Reproduce the Council controls and report matched post-press strata."""
from collections import Counter
from itertools import product
import json

from .executive_repair import PATHS, ROOT, Cart, develop, exact, summarize, lifetime, exam


def control():
    blind = Counter()
    for n in range(7):
        for commands in product(range(4), repeat=n):
            solved = 0
            for mask in range(4):
                body = Cart(mask)
                for k in commands:
                    if body.step(k)[1]:
                        break
                solved += int(exact(body))
            blind[solved] += 1
    assert max(blind) == 1
    timing = Counter()
    for chosen in product(range(4), repeat=4):
        leaked = 4*sum(s == chosen[s] for s in range(4))
        balanced = sum(s == chosen[t] for s, t in product(range(4), repeat=2))
        assert balanced == 4
        timing[leaked] += 1
    reference = {}
    for arm in ('intact', 'swap', 'repeat'):
        results = []
        for mask in range(4):
            body = Cart(mask, arm=arm)
            body.step(2)
            observed = body.touch
            for k, x in enumerate(observed):
                if x == 1:
                    body.step(k)
            body.step(3)
            results.append(int(exact(body)))
        reference[arm] = results
    contacts = Counter()
    for row in json.loads(PATHS.read_bytes()):
        if 237 <= row['seed'] <= 260:
            sites = develop(row, 0).sites
            contacts['sites'] += len(sites)
            for tag, pair in [('lamp',(0,1)), ('touch',(2,3)), ('all',range(4))]:
                n = sum(set(pair) <= set(v) for v in sites.values())
                contacts[tag] += n
                contacts[tag+'_boards'] += int(n > 0)
    return dict(blind=dict(blind), timing=dict(timing), reference=reference, contacts=contacts)


def audit(rows):
    c = Counter()
    for row in rows:
        t = row['trained']
        f = t['forks']
        full = all(f['intact']['exact'])
        both = all(s['actions'][0] == str(s['lamp']-1) for s in t['starts'])
        wrongs = [s for s in t['starts'] if s['mistake']]
        c['natural_boards'] += bool(wrongs)
        c['natural_full'] += bool(wrongs) and full
        c['trusted_full'] += both and full
        c['trusted'] += both
        c['accepted_errors'] += sum(s['mask'] != s['lamp'] for s in wrongs) if both else 0
        c['accepted_recovered'] += sum(s['recovered'] for s in wrongs) if both else 0
        for arm, tests in f.items():
            for i, win in enumerate(tests['exact']):
                c[f'{arm}_{i}'] += win
            c[arm+'_contacts'] += sum(a.count('2') for a in tests['actions'])
        category = 'joined' if row['direct'][1] else 'apart'
        c[category] += 1
        c[category+'_full'] += full
    return dict(**summarize(rows), **c)


def load(name):
    return json.loads((ROOT/(name+'.json')).read_bytes())


def witness(seed=241):
    row = next(r for r in json.loads(PATHS.read_bytes()) if r['seed'] == seed)
    net = develop(row, 0)
    lifetime(net, seed, 800)
    record = next(r for r in load('direct')['rows'] if r['seed'] == seed)
    assert exam(net) == record['trained']
    saved = net.checkpoint()
    trace = []
    cart = Cart(1, 2)
    for _ in range(8):
        signs = cart.sense()
        active, drive = net.currents(signs)
        requested = net.act(signs, plastic=False)
        _, done = cart.step(requested)
        trace.append(dict(senses=signs, active_sites=len(active), drive=drive,
                          physical=cart.log[-1]))
        if done:
            break
    assert net.checkpoint() == saved
    (ROOT/f'brain-{seed}.json').write_text(json.dumps(saved)+'\n', encoding='utf8')
    return trace


def adapt_counts(name):
    rows = load(name)
    if name == 'occasional':
        originals = {r['seed']:r['trained']['starts'] for r in load('direct')['rows']}
        for r in rows:
            assert r['before']['actions'] == [x['actions'] for x in originals[r['seed']]]
    prior = [r for r in rows if r['before']['accepts']]
    out = {'prior':[r['seed'] for r in prior]}
    for key in ('stable','changed'):
        for k in ('accepts','checks','verified','full'):
            out[key+'_'+k] = [r['seed'] for r in prior if r[key][k]]
    return out


if __name__ == '__main__':
    data = dict(controls=control(), witness=witness(), adapt=adapt_counts('adapt'),
                occasional=adapt_counts('occasional'))
    for name in ('first','repeat','direct','sham','sham_direct'):
        data[name] = audit(load(name)['rows'])
    data['spread'] = audit(load('first')['rows']+load('repeat')['rows'])
    for k in ('controls','spread','direct','sham_direct'):
        print(k, data[k])
    (ROOT/'audit.json').write_text(json.dumps(data, indent=2)+'\n', encoding='utf8')

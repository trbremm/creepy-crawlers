"""Observe moving mass on simple four-edge circuits without steering the tissue."""
from itertools import product
import json
from pathlib import Path
import random

from mendel.branch_field import circulation, grow_circulation
from volumes.branch_field import Circulation


def start(seed):
    rng = random.Random(seed)
    return grow_circulation(circulation(), {p:rng.randrange(4)
                            for p in product(range(6),range(6),range(4))})


def routes(net):
    return {p:{q:f for q,f in net.flow.stencil(p) if q != p} for p in net.phase}


def laps(paths, fired, survival):
    """Trace only the unit newly released at each currently firing source."""
    for a in sorted(fired):
        for b,x in paths[0][a].items():
            for c,y in paths[1][b].items():
                if c == a:
                    continue
                for d,z in paths[2][c].items():
                    if d == b or a not in paths[3][d]:
                        continue
                    cycle = (a,b,c,d)
                    first = x*y*z*paths[3][d][a]*survival**3
                    second = 0.
                    if len(paths) == 8:
                        second = first
                        for k,p in enumerate(cycle):
                            second *= survival*paths[4+k][p].get(cycle[(k+1)%4],0.)
                    yield cycle, first, second


def observe(net, sense=True, detail=False, plastic=True):
    paths = []
    fired = {p for p,v in net.phase.items() if v == 3}
    spikes = []
    for t in range(8):
        paths.append(routes(net))
        if t == 3:
            ready = {p for p,v in net.phase.items() if not v}
            drive = {p:sum(net.phase[q]==3 for _,q in net.contacts[p]) for p in ready}
        bound = net.tick(sense=sense, plastic=plastic)
        if t == 3:
            paid = bound
        spikes.append({p for p,v in net.phase.items() if v == 3})
    u = net.flow.spec['uptake']
    cycles = list(laps(paths,fired,1-u))
    returned = {}
    for cycle, mass, _ in cycles:
        p = cycle[0]
        returned[p] = returned.get(p,0.) + mass*u
    threshold = net.card['threshold']
    decisive = sorted(p for p,m in returned.items() if sense and drive.get(p)==1
                      and paid[p,0]-m < threshold <= paid[p,0])
    stats = dict(released=len(fired), first=sum(x for _,x,_ in cycles),
                 twice=sum(y for _,_,y in cycles), decisive=len(decisive),
                 active=len(spikes[-1]))
    if detail:
        return cycles, decisive, returned, paid, paths
    return stats, spikes


def assay(seed):
    net = start(seed)
    for _ in range(24):
        net.tick()
    state = net.checkpoint()
    blind = Circulation.restore(state)
    state['card']['flow']['drift'] = -1.
    reverse = Circulation.restore(state)
    live, spikes = observe(net)
    muted, other = observe(blind,False)
    backward, _ = observe(reverse)
    fresh = start(seed)
    for _ in range(24):
        fresh.tick(plastic=False)
    fixed, _ = observe(fresh, plastic=False)
    return dict(seed=seed, live=live, muted=muted, reverse=backward, ungrown=fixed,
                changed=sum(len(a^b) for a,b in zip(spikes,other)),
                rerouted=changes(net, blind))


def changes(a,b):
    x,y = routes(a),routes(b)
    return sum(x[p] != y[p] for p in x)


def intervene(before, p, dose):
    """Mask uptake at one receptor for one tick after the physical transfer."""
    a = Circulation.restore(before)
    b = Circulation.restore(before)
    normal = b.flow.tick

    def masked():
        bound = normal()
        bound[p,0] -= dose
        return bound

    b.flow.tick = masked
    a.tick()
    b.tick()
    b.flow.tick = normal
    assert a.flow.mobile == b.flow.mobile
    assert a.phase[p] == 0 and b.phase[p] == 3
    assert all(a.phase[q] == b.phase[q] for q in a.phase if q != p)
    for _ in range(4):
        a.tick()
        b.tick()
    return changes(a,b)


def scan(seed):
    net = start(seed)
    window = []
    hits = []
    for t in range(67):
        window.append((routes(net), {p for p,v in net.phase.items() if v == 3}))
        window = window[-4:]
        before = net.checkpoint()
        paid = net.tick()
        if t < 3:
            continue
        paths = [r for r,_ in window]
        returned = {}
        # Only the first lap is relevant here.
        for cycle,mass,_ in laps(paths,window[0][1],1-net.flow.spec['uptake']):
            p = cycle[0]
            returned[p] = returned.get(p,0.) + mass*net.flow.spec['uptake']
        threshold = net.card['threshold']
        for p,m in returned.items():
            if not paid[p,0]-m < threshold <= paid[p,0]:
                continue
            if net.phase[p] != 0:
                continue
            # A four-tick return to a formerly firing cell finds it ready.
            if sum(q in window[-1][1] for _,q in net.contacts[p]) == 1:
                hits.append(dict(t=t-3, site=p, total=paid[p,0], return_dose=m,
                                 changed_routes=intervene(before,p,m)))
    return dict(seed=seed, hits=hits)


if __name__ == '__main__':
    rows = [assay(i) for i in range(32)]
    dest = Path(__file__).resolve().parents[1]/'log/2026-12-17/circulation.json'
    dest.write_text('[\n'+',\n'.join(map(json.dumps,rows))+'\n]\n',encoding='utf8')
    for group in (rows[:8],rows[8:]):
        for key in ('live','muted','reverse','ungrown'):
            print(key,{k:sum(r[key][k] for r in group) for k in group[0][key]})
        print('seed counts',[(k,sum(bool(r['live'][k]) for r in group))
                             for k in ('twice','decisive','active')])
        print('changes',[(k,sum(bool(r[k]) for r in group)) for k in ('changed','rerouted')])

    hits = [scan(i) for i in range(32)]
    dest.with_name('circulation-hits.json').write_text(
        '[\n'+',\n'.join(map(json.dumps,hits))+'\n]\n',encoding='utf8')
    for group in (hits[:8],hits[8:]):
        print([len(r['hits']) for r in group],sum(bool(r['hits']) for r in group),
              sum(bool(h['changed_routes']) for r in group for h in r['hits']))

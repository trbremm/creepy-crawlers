"""Fresh frozen interventions and a many-to-one cycle map."""
from itertools import product
import json
from random import Random

from .topology import escher, scene, sense, truth, worker


def reverse_one(s,i):
    a,b = s['arrows'][i]
    s['arrows'][i] = (b,a)
    names = s['names']
    for j,line in enumerate(s['sentences']):
        x,word,y = line.split()
        if {x,y}=={names[a],names[b]}:
            s['sentences'][j] = f'{y} {word} {x}'
    # Preserve the measured coordinates and noise, swap endpoint brightness.
    for scan in s['scans']:
        def nearest(p):
            return min(range(len(names)),key=lambda k:sum(
                (u-v)**2 for u,v in zip(s['anchors'][k],p[:3])))
        if {nearest(p) for p in scan}=={a,b}:
            for p in scan:
                p[3] = round(p[3]+(1 if p[3]<.5 else -1),3)


def panel(seed,count):
    rng = Random(seed)
    worlds,expected,maps = [],[],[]
    def add(s,start,steps):
        views = {m:sense(s,m) for m in ['graph','cloud','text','bare']}
        worlds.append(dict(views=views,start=start,steps=steps))
        expected.append(truth(s['arrows'],start,steps))
    for _ in range(count):
        ids = rng.sample(range(4),4)
        for bits in product(range(2),repeat=3):
            edges = [(ids[0],j) if d==0 else (j,ids[0]) for d,j in zip(bits,sorted(ids[1:]))]
            add(scene(rng,4,edges),ids[0],2)
        n = rng.randrange(3,8)
        route = rng.sample(range(n+2),n+2)
        s = scene(rng,n+2,list(zip(route,route[1:])))
        add(s,route[0],n+2)
        reverse_one(s,n//2)
        add(s,route[0],n+2)
        if worlds[-2]['views']['bare']!=worlds[-1]['views']['bare']:
            raise ValueError('Direction leaked into bare view')
        small = rng.sample(range(n),n)
        big = rng.sample(range(2*n),2*n)
        for cycle in (small,big):
            edges = list(zip(cycle,cycle[1:]+cycle[:1]))
            add(scene(rng,len(cycle),edges),cycle[0],2*n+2)
        projection = [None]*(2*n)
        for i,j in enumerate(big):
            projection[j] = small[i%n]
        maps.append(projection)
    return worlds,expected,maps


def measure(traces,expected,maps):
    scores = dict(stars=0,both_paths=0,cycle_maps=0)
    for k,projection in enumerate(maps):
        start = 12*k
        row = traces[start:start+12]
        want = expected[start:start+12]
        scores['stars'] += sum(a==b for a,b in zip(row[:8],want[:8]))
        scores['both_paths'] += int(row[8:10]==want[8:10])
        scores['cycle_maps'] += int(row[10:]==want[10:] and
                                    [projection[i] for i in row[11]]==row[10])
    return scores


def challenge(opts):
    worlds,expected,maps = panel(opts.world,opts.count)
    report = dict(world=opts.world,count=opts.count,expected=expected,maps=maps)
    summary = {}
    for seed in (11,29,47):
        pupil = json.loads((opts.frozen/f'{seed}.json').read_bytes())
        out = worker(escher.grow(pupil['gene']),worlds,
                     ['mixed','text','graph','cloud','bare'],pupil['saved'])
        if out['saved']!=pupil['saved']:
            raise ValueError('Practice during challenge')
        report[str(seed)] = out['results']
        summary[seed] = {m:measure(t,expected,maps) for m,t in out['results'].items()}
    report['scores'] = summary
    (opts.out/'challenge.json').write_text(json.dumps(report,separators=(',',':'))+'\n','utf8')
    return summary

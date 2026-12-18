"""A Dreamscape room for learning a local walk across different media."""
from itertools import product
import json
from math import dist
from pathlib import Path
from random import Random
import subprocess

from mendel import escher
from .escher_school import ROOT, node_env

FILES = ['pandora/topology.mjs','volumes/topology.mjs','volumes/escher.mjs','volumes/voice.mjs']
ARMS = ['graph','cloud','text','mixed','bare','flip','ear','bridge','feet']


def signal(channel, end):
    return [int(i == 2*channel+end) for i in range(25)]


def lessons(seed, degree=2, swapped=False):
    rng = Random(seed)
    pairs, stars = [], []
    # Teacher shows isolated examples of arrow, intensity, feeds and follows.
    for channel,end in product(range(4),range(2)):
        pairs.append((signal(channel,end),end ^ (channel==3) ^ (swapped and channel>=2)))
    # Teach isolated stars with no node names or journeys. 0 means outgoing.
    for state in product((None,0,1),repeat=3):
        if state.count(None)<3-degree:
            continue
        x = [0]*25
        for slot,d in enumerate(state):
            if d is not None:
                x[2*slot+d] = 1
        y = [i for i,d in enumerate(state) if d==0]
        stars.append((x,3 if not y else y[0] if len(y)==1 else 4))
    return {name:[item for _ in range(48) for item in rng.sample(rows,len(rows))]
            for name,rows in [('pairs',pairs),('stars',stars)]}


def sense(scene,mode):
    """Supply endpoint binding, never the meaning of a verb or which way to walk."""
    anchors = scene['anchors']
    links = [[] for _ in anchors]
    def join(a,b,channel,blank=False):
        for end,(i,j) in enumerate(((a,b),(b,a))):
            links[i].append([j,[0]*25 if blank else signal(channel,end)])
    if mode=='graph':
        for a,b in scene['arrows']:
            join(a,b,0)
    elif mode in ('text','flip'):
        names = scene['names']
        for sentence in scene['sentences']:
            a,word,b = sentence.split()
            verb = ['feeds','follows'].index(word)
            join(names.index(a),names.index(b),2+(verb ^ (mode=='flip')))
    else:
        # A scan is an unordered pair of noisy endpoint clusters with intensity.
        for scan in scene['scans']:
            clusters = {}
            for *xyz,value in scan:
                i = min(range(len(anchors)),key=lambda j:dist(xyz,anchors[j]))
                clusters.setdefault(i,[]).append(value)
            if len(clusters)!=2:
                raise ValueError('Ambiguous scan')
            a,b = sorted(clusters,key=lambda i:sum(clusters[i])/len(clusters[i]))
            join(a,b,1,mode=='bare')
    return [[[k,j,x] for k,(j,x) in enumerate(sorted(row))] for row in links]


def scene(rng,n,edges):
    names = rng.sample(['n'+str(i) for i in range(1000)],n)
    anchors = rng.sample(list(product(range(-3,4),repeat=3)),n)
    scans,sentences = [],[]
    for a,b in edges:
        sentences.append(rng.choice([f'{names[a]} feeds {names[b]}',f'{names[b]} follows {names[a]}']))
        scan = [[*(round(c+rng.uniform(-.12,.12),3) for c in anchors[i]),
                 round(end+rng.uniform(-.05,.05),3)]
                for end,i in enumerate((a,b)) for _ in range(4)]
        rng.shuffle(scan)
        scans.append(scan)
    rng.shuffle(scans)
    rng.shuffle(sentences)
    return dict(names=names,anchors=anchors,arrows=edges,scans=scans,sentences=sentences)


def truth(edges,node,steps):
    trace = []
    for _ in range(steps):
        far = [b for a,b in edges if a==node]
        if len(far)!=1:
            return trace+['fork' if far else 'stop']
        node = far[0]
        trace.append(node)
    return trace


def dreams(seed,count):
    rng = Random(seed)
    for _ in range(count):
        n = rng.randrange(6,11)
        ids = rng.sample(range(n),n)
        path = list(zip(ids[:-2],ids[1:-1]))
        a,b,c = ids[:3]
        for kind,edges,start in [
            ('path',path,a),('cycle',path+[(ids[-2],a)],a),
            ('island',path,ids[-1]),('fork',path[:1]+[(b,c),(b,ids[-1])],a),
            ('merge',path+[(ids[-1],b)],a),('forward',path,b),
            ('reverse',[(j,i) for i,j in path],b)]:
            s = scene(rng,n,edges)
            views = {m:sense(s,m) for m in ['graph','text','cloud','bare','flip']}
            yield s,dict(start=start,steps=n+1,views=views),dict(
                kind=kind,expected=truth(edges,start,n+1))


def worker(board,worlds,arms,saved=None,training=None):
    escher.say_back(board)
    cmd = ['node','--permission',*['--allow-fs-read='+f for f in FILES],FILES[0]]
    packet = dict(board=board,worlds=worlds,arms=arms,saved=saved,lessons=training)
    return json.loads(subprocess.check_output(cmd,cwd=ROOT,env=node_env(),
                      input=json.dumps(packet).encode(),timeout=120))


def score(labels,results):
    scores = {}
    for mode,traces in results.items():
        by = {}
        for label,trace in zip(labels,traces,strict=True):
            kind = label['kind']
            by[kind] = by.get(kind,0)+int(trace==label['expected'])
        scores[mode] = by
    return scores


def arguments(p):
    modes = p.add_mutually_exclusive_group()
    modes.add_argument('--generate',action='store_true',help='Export all scenes without schooling')
    modes.add_argument('--associate',action='store_true',help='Use graph responses to ground other views')
    modes.add_argument('--frozen',type=Path,help='Challenge saved pupils without practice')
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--world',type=int,default=173)
    p.add_argument('--count',type=int,metavar='N',default=12,help='Sets of seven scenes, 1 to 64')


def run(opts):
    if not 1<=opts.count<=64:
        raise ValueError('Expected 1 to 64 sets')
    folder = opts.out
    folder.mkdir(parents=True,exist_ok=False)
    if opts.generate:
        with (folder/'scenes.jsonl').open('w',encoding='utf8') as f:
            for s,w,label in dreams(opts.world,opts.count):
                f.write(json.dumps(dict(scene=s,start=w['start'],steps=w['steps']))+'\n')
        return dict(scenes=opts.count*7)
    if opts.associate:
        return associate(opts)
    if opts.frozen:
        from .topology_transfer import challenge
        return challenge(opts)
    scenes,worlds,labels = zip(*dreams(opts.world,opts.count))
    def record(name,value):
        (folder/name).write_text(json.dumps(value,separators=(',',':'))+'\n','utf8')
    record('example.json',dict(scene=scenes[0],start=worlds[0]['start']))
    record('exam.json',dict(world=opts.world,count=opts.count,labels=labels))
    summary = {}
    for seed in (11,29,47):
        board = escher.grow(escher.retina(seed))
        cold = worker(board,worlds,['mixed'])
        trained = worker(board,worlds,['mixed'],training=lessons(seed))
        name = f'{seed}.json'
        record(name,dict(gene=board['gene'],saved=trained['saved']))
        restored = json.loads((folder/name).read_bytes())
        replay = worker(escher.grow(restored['gene']),worlds,ARMS,restored['saved'])
        results = replay['results']
        if replay['saved']!=trained['saved'] or results['mixed']!=trained['results']['mixed']:
            raise ValueError('Restart changed pupil or walk')
        results['cold'] = cold['results']['mixed']
        opposite = worker(board,worlds,['graph','text','flip'],training=lessons(seed,swapped=True))
        results.update({'swapped_'+k:v for k,v in opposite['results'].items()})
        record(f'traces-{seed}.json',results)
        summary[seed] = score(labels,results)
    record('scores.json',summary)
    return {seed:{m:sum(v.values()) for m,v in scores.items()} for seed,scores in summary.items()}


def paired_lessons(seed,condition):
    rows = lessons(seed)
    rows['pairs'] = [(x,y) for x,y in rows['pairs'] if any(x[:2])]
    rows['matches'] = []
    rng = Random(seed+10000)
    for _ in range(48):
        s = scene(rng,2,[tuple(rng.sample(range(2),2))])
        graph = sense(s,'graph')
        for mode in ('cloud','text'):
            other = sense(s,mode)
            for i in range(2):
                j = 1-i if condition=='crossed' else i
                if condition!='alone':
                    rows['matches'].append((graph[i][0][2],other[j][0][2]))
    return rows


def associate(opts):
    _,worlds,labels = zip(*dreams(opts.world,opts.count))
    summary = {}
    evidence = dict(world=opts.world,count=opts.count,labels=labels)
    for seed in (11,29,47):
        board = escher.grow(escher.retina(seed))
        summary[seed] = {}
        for mode in ('alone','paired','crossed'):
            pupil = worker(board,[],[],training=paired_lessons(seed,mode))['saved']
            if mode=='paired':
                path = opts.out/f'{seed}.json'
                path.write_text(json.dumps(dict(gene=board['gene'],saved=pupil))+'\n','utf8')
                pupil = json.loads(path.read_bytes())['saved']
            trial = worker(board,worlds,['graph','text','cloud','mixed','flip'],pupil)
            if trial['saved']!=pupil:
                raise ValueError('Practice during association test')
            evidence[f'{seed}-{mode}'] = trial['results']
            scores = score(labels,trial['results'])
            summary[seed][mode] = {m:sum(v.values()) for m,v in scores.items()}
    evidence['scores'] = summary
    (opts.out/'association.json').write_text(json.dumps(evidence,separators=(',',':'))+'\n','utf8')
    return summary

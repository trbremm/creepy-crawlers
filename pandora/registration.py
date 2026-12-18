"""Compare growth under identical dreams with a one-verb counterfactual."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from mendel import registration, cajal
from .topology import ROOT, FILES, node_env, paired_lessons, dreams, signal, score

PROBES = [signal(i,j) for i in range(4) for j in range(2)]
TARGET = [0,1,0,1,0,1,1,0]


def run(gene,worlds=(),arms=(),saved=None,lessons=None,variants=None):
    board = registration.grow(gene)
    cmd = ['node','--permission',*['--allow-fs-read='+f for f in FILES],FILES[0]]
    packet = dict(board=board,worlds=worlds,arms=arms,saved=saved,lessons=lessons,
                  probes=PROBES,variants=variants)
    data = subprocess.check_output(cmd,cwd=ROOT,env=node_env(),
                                   input=json.dumps(packet).encode(),timeout=120)
    return json.loads(data)


def exchange(a,b,sites):
    state = deepcopy(a)
    for row,other in zip(state['ear']['weights'],b['ear']['weights'],strict=True):
        for i in sites:
            row[i] = other[i]
    return state


def study(seed,kind,worlds,labels,out):
    card = registration.write(seed,kind)
    school = paired_lessons(seed,'paired')
    reverse = deepcopy(school)
    for i,(g,x) in enumerate(reverse['matches']):
        if x[4] or x[5]:
            reverse['matches'][i] = ([g[1],g[0],*g[2:]],x)
    for (g,x),(h,y) in zip(school['matches'],reverse['matches'],strict=True):
        if x!=y or (g!=h)!=bool(x[4] or x[5]):
            raise ValueError('Non-verb lesson changed')
    arms = ['mixed','text','graph','cloud','ear']
    base = run(card,lessons=paired_lessons(seed,'alone'))
    learned = run(card,worlds,arms,lessons=school)
    twin = run(card,worlds,arms,lessons=reverse)
    a,b = learned['saved'],twin['saved']
    if a['feet']!=b['feet']:
        raise ValueError('Navigator drift')
    path = out/f'{seed}-{kind}.json'
    def save(obj):
        path.write_text(json.dumps(obj,separators=(',',':'),allow_nan=False)+'\n','utf8')
    save(dict(gene=card,saved=a))
    checkpoint = json.loads(path.read_bytes())
    # Difference in the two output currents from each contact, comparing
    # matched vs inverted instruction and subject vs object of feeds.
    def pref(state,i):
        w = state['ear']['weights']
        return w[0][i]-w[1][i]
    p,q = learned['probes'][4:6]
    delta = [pref(a,i)-pref(b,i) for i in range(26)]
    drive = [v*(p['x'][i]-q['x'][i]) for i,v in enumerate(delta)]
    ranked = sorted(range(25),key=lambda i:-abs(drive[i]))
    cuts = {'original':[4,5],'top':ranked[:2],'low':ranked[-2:],'sheet':ranked,'bias':[25]}
    cuts.update({str(i):ranked[:i] for i in range(1,26)})
    restored = run(checkpoint['gene'],worlds,arms,checkpoint['saved'],
                   variants=[exchange(a,b,idx) for idx in cuts.values()])
    if any(restored[k]!=learned[k] for k in ('saved','results','probes')):
        raise ValueError('Restart changed response')
    if not all(x['volume']==y['volume']==z['volume'] for x,y,z in
               zip(base['probes'],learned['probes'],twin['probes'],strict=True)):
        raise ValueError('Unexpected sensory memory')
    changes = dict(zip(cuts,restored['interventions'],strict=True))
    def totals(trial):
        return {k:sum(v.values()) for k,v in score(labels,trial['results']).items()}
    def actions(trial):
        return [v['action'] for v in trial['probes']]
    mag = sum(map(abs,drive))
    transplant = run(card,worlds,['mixed','text','graph','cloud'],exchange(a,b,ranked[:2]))
    summary = dict(seed=seed,kind=kind,walks=totals(learned),opposite=totals(twin),
                   transplant=totals(transplant),
                   base=actions(base),actions=actions(learned),reverse=actions(twin),
                   top=changes['top'],low=changes['low'],sites=ranked[:2],
                   effective=mag**2/sum(x*x for x in drive) if mag else 0,
                   first_swap=next((i for i in range(1,26) if changes[str(i)][4:6]==[1,0]),None))
    save(dict(gene=card,lesson_hash=sha256(cajal.canonical(school).encode()).hexdigest(),
              base=base,learned=learned,twin=twin,transplanted=transplant["results"],delta=delta,drive=drive,cuts=cuts,
              changes=changes,summary=summary))
    print(seed,kind,summary['walks'],round(summary['effective'],2),summary['first_swap'],flush=True)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--world',type=int,default=4187)
    args = parser.parse_args()
    args.out.mkdir(parents=True)
    _,worlds,labels = zip(*dreams(args.world,12))
    with ThreadPoolExecutor(max_workers=3) as pool:
        jobs = [pool.submit(study,s,k,worlds,labels,args.out)
                for s in (11,29,47) for k in registration.KINDS]
        rows = [job.result() for job in jobs]
    (args.out/'report.json').write_text(json.dumps(dict(world=args.world,labels=labels,rows=rows),
                                                 indent=2)+'\n','utf8')


if __name__=='__main__':
    main()

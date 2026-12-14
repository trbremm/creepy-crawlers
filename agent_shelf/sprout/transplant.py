"""Replay a developmental genome in a sibling body. No fitting of the genome."""
import argparse
import json
import numpy as np
import torch
from development import Body, ROOT, VOCAB, prepare, birth, teach, check, SITES


def pair(body,i,overlap):
    onset = [1,2,0,2,0,1,2,0][i]
    stable,noise = [prepare(body,120700+i,i,onset,k,overlap) for k in (True,False)]
    a,b = [w['stages'][-1][0] for w in (stable,noise)]
    assert np.array_equal(a[:,5]!=a[:,6],b[:,5]!=b[:,6])
    assert np.array_equal(stable['stages'][onset][0],noise['stages'][onset][0])
    return stable,noise


def replay(body,g,i,overlap):
    world,noise = pair(body,i,overlap)
    event = birth(g,world)
    graft,n = teach(g,event)
    random,k = teach(g,event,random_seed=120900+i)
    assert n==k
    return dict(addr=world['addr'],onset=world['onset'],born=event is not None,
                when=event[0] if event else None,site=event[1] if event else None,
                noise=birth(g,noise) is not None,lessons=n,
                selected=check(body,world,graft),random=check(body,world,random),
                none=check(body,world,None))


def watch(body,g,i,overlap):
    world,noise = pair(body,i,overlap)
    for name,w in [('stable',world),('noise',noise)]:
        print(name,'speaker, query, step',w['addr'],'onset round',w['onset']+1)
        for t,(_,features) in enumerate(w['stages']):
            score = features @ g[:7]
            print('round',t+1,'best bid',round(score.max(),3),'contact',SITES[score.argmax()])
            if score.max()>0:
                break
        graft,n = teach(g,birth(g,w))
        print('lessons',n)
        if graft is None:
            continue
        print('scope (speaker, query)',graft[1])
        for a,b in np.argwhere(graft[2]>0):
            print(VOCAB[a],'->',VOCAB[b],round(float(graft[2][a,b]),2))
        s,q,t = w['addr']
        x,y,old,*_ = body.pool['test',q]
        new = body.run(s,q,graft)
        target = y.copy()
        target[:,t] = w['trans'][y[:,t]]
        ok = (new==target).all(1)&(new!=old).any(1)&np.isin(y[:,t],w['taught'])
        if ok.any():
            j = ok.argmax()
            for group in [x,old,new]:
                print(' '.join(VOCAB[v] for v in group[j]))


if __name__=='__main__':
    torch.set_num_threads(1)
    p = argparse.ArgumentParser()
    p.add_argument('--watch',nargs=3,type=int,metavar=('BODY','GENOME','ADDRESS'))
    p.add_argument('--overlap',action='store_true')
    args = p.parse_args()
    genes = {r['seed']:np.array(r['genome']) for r in json.loads((ROOT/'development.json').read_text())}
    if args.watch:
        host,donor,i = args.watch
        watch(Body(host),genes[donor],i,args.overlap)
    else:
        results = []
        for seed in genes:
            body = Body(seed)
            for donor in sorted({seed,47}):
                for overlap in (False,True):
                    rows = [replay(body,genes[donor],i,overlap) for i in range(8)]
                    results.append(dict(body=seed,controller=donor,overlap=overlap,rows=rows))
                    print(seed,donor,overlap,sum(r['born'] for r in rows),sum(r['noise'] for r in rows),
                          *[sum(r[m]['correct'] for r in rows) for m in ['selected','random','none']],
                          sum(r['selected']['lost'] for r in rows),sum(r['selected']['changed'] for r in rows))
        path = ROOT/'transplant.json'
        encoded = json.dumps(results,default=lambda x:x.tolist())
        if path.exists():
            assert json.loads(encoded)==json.loads(path.read_text())
        else:
            with path.open('x') as out:
                out.write(encoded+'\n')

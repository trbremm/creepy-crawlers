"""Matched offline rehearsals. Evaluation has no port back to either volume."""
from concurrent.futures import ThreadPoolExecutor
from .cord_life import founder,worker,day,encode


def cells(states,i,h):
    return states[i]['brains'][h]['ears']['cells']


def score(events,dusk,dawns,rate):
    def loss(a,b):
        return sum((x-y)**2 for x,y in zip(a,b))
    wake=dict(n=0,learned=0.,fixed=0.,keep=0.)
    sleep=dict(n=0,**{k:0. for k in dawns})
    previous={}
    for h,e in events:
        j=e['address']
        actual=e['achieved']
        if (h,j) in previous:
            prev=previous[h,j]
            keep=prev['prior']
            fixed=[x+rate*(y-x) for x,y in zip(keep,prev['achieved'])]
            wake['n']+=1
            wake['learned']+=loss(prev['written'],actual)
            wake['fixed']+=loss(fixed,actual)
            wake['keep']+=loss(keep,actual)
        elif dusk['brains'][h]['ears']['pressure'][5*j+4]:
            sleep['n']+=1
            for name,state in dawns.items():
                sleep[name]+=loss(state['brains'][h]['ears']['cells'][j]['conductance'],actual)
        previous[h,j]=e
    return dict(wake=wake,sleep=sleep)


def trial(config,seed,frames=220):
    states=None
    for d in range(4):
        with worker(config,states) as w:
            day(w,seed+100*d,frames)
            if d<3:
                w(night='dream')
            states=w(save=True)
    dawns={}
    work={}
    for mode in ('dream','uniform','misroute','rest'):
        with worker(config,states) as w:
            work[mode]=w(night=mode)
            dawns[mode]=w(save=True)
    counts=[]
    for i in range(2):
        counts.append({})
        for key in ('wake','sleep'):
            contacts=[c['credit'][key] for h in range(2) for c in cells(states,i,h)]
            weights=[c['weight'] for c in contacts]
            counts[i][key]=dict(returns=sum(c['returns'] for c in contacts),
                                lo=min(weights),hi=max(weights),active=sum(x!=0 for x in weights))
    results={}
    for mode in dawns:
        events=[[],[]]
        def observe(i,cmd):
            events[i].extend((h,e) for h,e in enumerate(cmd['outcomes']) if e)
        with worker(config,dawns[mode]) as w:
            stats=day(w,seed+1000,frames,observe)
        for i,m in enumerate(stats):
            m.update(score(events[i],states[i],{k:v[i] for k,v in dawns.items()},
                           config['board']['body']['ears']['motor']['rate']))
        results[mode]=stats
    return dict(seed=seed,frames=frames,credit=counts,work=work,results=results)


if __name__=='__main__':
    c=founder(True)
    with ThreadPoolExecutor(3) as pool:
        for record in pool.map(lambda s:trial(c,s),(71,83,97)):
            print(encode(record).decode(),flush=True)

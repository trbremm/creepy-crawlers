"""Exploratory sensitivity test. Tune on a separate zero-bend reference only."""
from .resistance import *
from copy import deepcopy


def clone(board):
    fresh=birth(board,0)
    fresh['bend']=[0.]*len(board['bonds'])
    return fresh


def pulse(run,b,reference,r,speed):
    s=deepcopy(reference)
    s['seams']['resistance']=r
    result=run(b,s,inputs(20,10,[speed,0])+inputs(30,40))
    return result


def batch_edge(args):
    b,ref,speed,group=args
    results=[]
    with worker() as run:
        for i,r in group:
            y=pulse(run,b,ref,r,speed)
            s=y['state']['seams']
            results.append(dict(id=i,flips=s['count'],indices=[k for k,x in enumerate(s['sign']) if x<0],
                                heading=measure(y['rows'][-1]),commands=digest([measure(x)[:2] for x in y['rows']])))
    return results


def main(folder):
    b=resistance.grow(resistance.write())
    with worker() as run:
        ref=run(b,clone(b),inputs(0,20))['state']
        reference=run(b,clone(b),inputs(0,260))['state']['seams']['resistance']
        lo,hi=0.,.05
        def flips(speed):return pulse(run,b,ref,reference,speed)['state']['seams']['count']
        assert not flips(lo) and flips(hi)
        for _ in range(40):
            mid=(lo+hi)/2
            if flips(mid):hi=mid
            else:lo=mid
    print('Probe speed',hi,flush=True)
    data=[json.loads(line) for line in (folder/'births.jsonl').read_text().splitlines()]
    assert len(data)==N
    g=[(a['id'],a['quiet']['resistance']) for a in data]
    result=[]
    with ThreadPoolExecutor(max_workers=5) as pool:
        for chunk in pool.map(batch_edge,[(b,ref,hi,g[j:j+25]) for j in range(0,N,25)]):
            result.extend(chunk)
    from collections import Counter
    counts=Counter(tuple(r['indices']) for r in result)
    save(folder/'edge-rows.json',result)
    report=dict(speed=hi,maps={str(k):v for k,v in counts.items()},sequences=len(set(r['commands'] for r in result)),
                controls=[])
    with worker() as run:
        # All other variables identical. Check up to four examples from each observed outcome.
        for key in counts:
            for i in [r['id'] for r in result if tuple(r['indices'])==key][:4]:
                checks=[]
                for factor in (.99,1.,1.01):
                    y=pulse(run,b,ref,g[i][1],hi*factor)
                    if factor==1:
                        assert digest([measure(x)[:2] for x in y['rows']])==result[i]['commands']
                    late=run(b,y['state'],inputs(70,160))
                    checks.append(dict(flips=y['state']['seams']['count'],end=measure(late['rows'][-1])))
                report['controls'].append(dict(id=i,probes=checks))
    save(folder/'edge.json',report)
    print(report['maps'],report['sequences'])


def release(folder):
    from .seam_controls import roll
    b=resistance.grow(resistance.write())
    speed=load(folder/'edge.json')['speed']
    outcomes=load(folder/'edge-rows.json')
    vectors=[json.loads(line)['quiet']['resistance'] for line in (folder/'births.jsonl').read_text().splitlines()]
    ids=[next(x['id'] for x in outcomes if x['flips']==k) for k in (0,1)]
    with worker() as run:
        ref=run(b,clone(b),inputs(0,20))['state']
        states=[]
        for i in ids:
            y=pulse(run,b,ref,vectors[i],speed)
            end=run(b,y['state'],inputs(70,160))['state']
            end['time']=25.9
            states.append(end)
        assert [x['seams']['sign'].count(-1) for x in states]==[0,1]
        # Until the first flip all loads are identical, so test the extrema of initial resistance.
        boundary=[]
        for fn in (min,max):
            envelope=list(map(fn,zip(*vectors)))
            lo,hi=.99*speed,1.01*speed
            def flips(v):return pulse(run,b,ref,envelope,v)['state']['seams']['count']
            assert not flips(lo) and flips(hi)
            for _ in range(35):
                mid=(lo+hi)/2
                if flips(mid):hi=mid
                else:lo=mid
            boundary.append(hi)
    stats=dict(ids=ids,local_crossings=boundary)
    for arm in ('intact','repair','one_seam'):
        pair=deepcopy(states)
        if arm=='repair':
            pair[1]['seams']['sign'][35]=1
        if arm=='one_seam':
            pair[1]=deepcopy(pair[0])
            pair[1]['seams']['sign'][35]=-1
        stats[arm]=roll(('edge-'+arm,pair,folder),genome=resistance,runtime=worker)
    save(folder/'release.json',stats)
    print(stats)


if __name__=='__main__':
    main(Path(sys.argv[1]))
    release(Path(sys.argv[1]))


"""Embryogenesis II. Replays use a new worker without a live hive or radio."""
import json
import math
import statistics as st
import sys
import networkx as nx
from .embryogenesis import MODULE,anatomy
from .symphony import life,worker,NAMES,summary
from mendel.embryogenesis_ii import write,grow

ARMS=('woven','aligned','parallel','single','noPhase','elastic','frozen')


def inspect(g,s):
    # Contract all levels at an address for the spatial test, and repeat
    # community detection on the actual uncontracted layer graph.
    n=len(g['xyz'])
    levels=len(s['cells'])//n
    graph=nx.Graph()
    density={}
    for e in s['bonds']:
        a,b=e['a'],e['b']
        i,j=a//levels,b//levels
        if i!=j:
            density[i*n+j]=density.get(i*n+j,0)+e['gain']/levels
        if graph.has_edge(a,b):
            graph[a][b]['weight']+=e['gain']
        else:
            graph.add_edge(a,b,weight=e['gain'])
    links={str(k):(v-1)/.45 for k,v in density.items()}
    result,hub,sham=anatomy(g,dict(s,links=links))
    groups=nx.community.louvain_communities(graph,weight='weight',seed=0)
    result['layers']=sorted(map(len,groups),reverse=True)
    result['material']=[]
    for k in range(levels):
        bonds=[e for e in s['bonds'] if e['a']%levels==k]
        cells=[c for c in s['cells'][k::levels] if c]
        result['material'].append(dict(
            meanGain=round(st.mean(e['gain'] for e in bonds),6),
            sdGain=round(st.pstdev(e['gain'] for e in bonds),6),
            deformation=round(st.mean(abs(e['rest']) for e in bonds),6),
            tuned=round(st.mean(abs(c['gain']-1) for c in cells),6),
            yielded=sum(abs(e['rest'])>1e-4 for e in bonds)))
    return result,hub,sham


def replay(call,i,state,tape,cut,hub,sham):
    call(id=i,cache=state)
    def play(**extra):
        call(id=i,reset=True,cached=True,cut={**cut,**extra})
        return call(id=i,tape=[sample for sample,c,h in tape])
    native=play()
    assert native==[c for sample,c,h in tape]
    def rms(a,b):
        return math.sqrt(st.mean(math.dist(x['xy'],y['xy'])**2 for x,y in zip(a,b)))
    def influence(nodes):
        return rms(play(remove=nodes),play(remove=nodes,deaf=True))
    intact=rms(native,play(deaf=True))
    assert intact>0
    effects=dict(rms=round(intact,8),hubLoss=round(1-influence(hub)/intact,6),
                 shamLoss=round(1-influence(sham)/intact,6))
    if not cut:
        for key in ('uniform','straight','frozen','noPhase'):
            effects[key]=round(rms(native,play(**{key:True})),9)
    assert play()==native
    return effects


def study(seed,arms=ARMS,regulate=False):
    boards=[grow(write(regulate),seed+10000*i) for i in range(2)]
    with worker(boards,MODULE) as call,worker(boards,MODULE) as test:
        for arm in arms:
            assert arm in ARMS or arm=='pooled'
            cut={} if arm=='woven' else {arm:True}
            states=[None,None]
            rows,_=life(call,seed,380,cut=cut,states=states)
            for i,(g,s,r) in enumerate(zip(boards,states,rows)):
                assert len(set(s['ids']))==g['budget']
                anatomy_stats,hub,sham=inspect(g,s)
                effects=replay(test,i,s,r[-20:],cut,hub,sham)
                movement=summary(r)
                print(json.dumps(dict(seed=seed,body=NAMES[i],arm=arm,regulate=regulate,
                    **{k:movement[k] for k in ('moving','contacts','tiles','codes','simultaneous')},
                    **anatomy_stats,**effects),sort_keys=True,allow_nan=False),flush=True)


if __name__=='__main__':
    args=sys.argv[2:]
    study(int(sys.argv[1]),[a for a in args if a!='--passive'] or ARMS,'--passive' not in args)

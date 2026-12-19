"""Paired pressure embryos. Run python -m pandora.embryogenesis SEED."""
import json
import math
import sys
import statistics as stats
import networkx as nx
from mendel.embryogenesis import write,grow
from .symphony import life,worker,NAMES,summary

MODULE='pandora/embryogenesis.mjs'
ZONES={'territory':{},'open':{'open':True},'localSpin':{'localSpin':True}}
CASES={'outside':{},'inside':{},'uniform':{},'geometry':{'geometry':True},
       'synchronous':{'sync':True},'amplitude':{'envelope':True},'oneScale':{'single':True}}


def anatomy(g,s,opened=False):
    # Independent evaluator. Neither routes nor partition labels return to the brain.
    graph=nx.Graph()
    n=len(g['xyz'])
    graph.add_nodes_from(sorted(s['ids']))
    for i in graph:
        for j in g['neighbors'][i]:
            if j<i and j in graph:
                a,b=(s['links'][str(k)] for k in (n*i+j,n*j+i))
                weight=1+.45*(a+b)/2
                if 'front' in s and not opened and s['front'][i][1]!=s['front'][j][1]:
                    weight*=g['seam']
                graph.add_edge(i,j,weight=weight,time=1/weight)
    ports=g['ports']
    inputs,outputs=ports[:21],ports[21:]
    regions=nx.voronoi_cells(graph,ports,weight='time')
    labels={i:k for k,region in regions.items() for i in region}
    borders={i for i in graph if any(labels[i]!=labels[j] for j in graph[i])}
    paths=nx.betweenness_centrality_subset(graph,inputs,outputs,weight='time')
    interior=set(graph)-set(ports)
    def depth(i):
        return min(min(v,7-v) for v in g['xyz'][i])
    # Locate densest patch of path traffic anywhere without using its coordinates.
    def patch(i):
        return ({i}|set(graph[i]))&interior
    def load(i):
        return sum(paths[j] for j in patch(i))
    hub=max(sorted(interior),key=load)
    center=sorted(patch(hub))
    used=set(center)
    sham=[]
    for i in center:
        def cost(j):
            return (abs(len(graph[i])-len(graph[j])),abs(depth(i)-depth(j)),
                    abs(s['born'][str(i)]-s['born'][str(j)]),j)
        j=min(interior-used,key=cost)
        sham.append(j)
        used.add(j)
    largest=graph.subgraph(max(nx.connected_components(graph),key=len))
    sizes=[]
    for seed in range(3):
        clusters=nx.community.louvain_communities(largest,seed=seed,weight='weight')
        sizes.append(sorted(map(len,clusters),reverse=True))
    paired=all(len(a)==2 and a[1]>=.35*len(graph) for a in sizes)
    events=s['events']
    def band(k):
        return round(stats.mean(e[k] for e in events if e[0] in borders),6)
    return dict(connected=len(largest),communities=sizes,paired=paired,
                position=g['xyz'][hub],depth=depth(hub),sites=len(center),
                traffic=round(load(hub)/max(1,sum(paths.values())),5),
                areas=sorted(len(regions[i]) for i in ports),
                seam=len(borders),fine=band(2),coarse=band(3)),center,sham


def replay(call,i,state,tape,cut,center,sham):
    def play(**extra):
        call(id=i,reset=True,state=state,cut={**cut,**extra})
        return call(id=i,tape=[sample for sample,c,h in tape])
    original=[c for sample,c,h in tape]
    assert play()==original
    def response(nodes):
        a,b=play(remove=nodes),play(remove=nodes,deaf=True)
        return math.sqrt(stats.mean(math.dist(x['xy'],y['xy'])**2 for x,y in zip(a,b)))
    intact=response([])
    lost=[round(1-response(nodes)/max(intact,1e-14),5) for nodes in (center,sham)]
    assert play()==original
    return dict(rms=round(intact,7),hubLoss=lost[0],shamLoss=lost[1])


def study(seed,cases=CASES,frames=380):
    baseline={}
    for name in cases:
        cut=(ZONES if name in ZONES else CASES)[name]
        origin=name if name in ('inside','uniform') else 'outside'
        boards=[grow(write(name in ZONES),seed+10000*i,origin) for i in range(2)]
        states=[None,None]
        with worker(boards,MODULE) as call:
            rows,_=life(call,seed,frames,cut=cut,states=states)
        with worker(boards,MODULE) as run:
            for i,(g,s,r) in enumerate(zip(boards,states,rows)):
                assert len(s['ids'])==len(set(s['ids']))==g['budget']
                anatomy_stats,hub,sham=anatomy(g,s,cut.get('open',False))
                effect=replay(run,i,s,r[-20:],cut,hub,sham)
                if name in ('outside','territory'):
                    baseline[i]=set(s['ids'])
                movement=summary(r)
                print(json.dumps(dict(seed=seed,body=NAMES[i],case=name,
                    changed=len(set(s['ids'])-baseline.get(i,set(s['ids']))),
                    **{k:movement[k] for k in ('moving','contacts','tiles','codes','simultaneous')},
                    **anatomy_stats,**effect),sort_keys=True),flush=True)


if __name__=='__main__':
    study(int(sys.argv[1]),sys.argv[2:] or CASES)

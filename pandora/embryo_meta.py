"""Paired traction perturbation. Run python -m pandora.embryo_meta 1601 1699 1783."""
import json
import math
import statistics as st
import sys
from .embryogenesis_ii import MODULE,write,grow,worker,life,NAMES,inspect


def patches(g,s):
    interior=set(s['ids'])-set(g['ports'])
    def patch(i):
        return sorted(({i}|set(g['neighbors'][i]))&interior)
    def score(i):
        return st.mean(abs(s['traces'][-1][j]) for j in patch(i))
    def depth(i):
        return min(min(v,7-v) for v in g['xyz'][i])
    # Locate a regulatory patch on pre-perturbation history only.
    valid=[i for i in sorted(interior) if len(patch(i))>=4]
    i=max(valid,key=score)
    target=patch(i)
    def age(j):
        return st.mean(s['born'][str(k)] for k in patch(j))
    j=min((k for k in valid if not set(target).intersection(patch(k))),
          key=lambda k:(abs(len(target)-len(patch(k))),abs(depth(k)-depth(i)),abs(age(k)-age(i)),k))
    return dict(peak=g['xyz'][i],other=g['xyz'][j],metaDepth=depth(i),
                peakSize=len(target),controlSize=len(patch(j)),signal=score(i),
                controlSignal=score(j)),target,patch(j)


def examine(call,i,state,tape,twin,hub,sham,peak,other):
    call(id=i,cache=state)
    floor,cmd=twin
    change=[sample for sample,c,h in tape]
    baseline=[]
    for sample,c,h in tape:
        sensed=floor.advance(cmd,sample['t']-floor.t)
        baseline.append(dict(sensed,light=sample['light']))
        cmd=c
    def replay(stream,cut):
        call(id=i,reset=True,cached=True,cut=cut)
        return call(id=i,tape=stream)
    original=[c for sample,c,h in tape]
    metrics={}
    for name,cut in [('intact',{}),('peak',dict(mute=peak)),('matched',dict(mute=other)),
                     ('hub',dict(mute=hub)),('sham',dict(mute=sham)),
                     ('upOnly',dict(upOnly=True)),('scramble',dict(scramble=True)),
                     ('equal',dict(equal=True)),('flat',dict(flatMetric=True)),
                     ('fundamental',dict(fundamental=True))]:
        a=replay(change,cut)
        if not cut:
            assert original==a
        # The return modifies learning after propagation, never the first intent.
        assert original[0]['xy']==a[0]['xy']
        b=replay(baseline,cut)
        pressure=[abs(x['deviation']-y['deviation']) for x,y in zip(a,b)]
        def rms(stream):
            return math.sqrt(st.mean(math.dist(x['xy'],y['xy'])**2 for x,y in zip(a,stream)))
        metrics[name]=[round(v,10) for v in (st.mean(pressure[:8]),st.mean(pressure[-8:]),
                       st.mean(pressure),rms(b),rms(original),st.mean(x['deviation'] for x in a))]
    assert replay(change,{})==original
    return metrics


def trial(seeds):
    for seed in seeds:
        boards=[grow(write(True,True),seed+10000*i) for i in range(2)]
        states=[None,None]
        twins=[None,None]
        with worker(boards,MODULE) as call:
            rows,_=life(call,seed,400,states=states,tail=40,twins=twins,
                        traction=lambda t:1. if t<360 else .4)
        with worker(boards,MODULE) as run:
            for i,(g,s,r) in enumerate(zip(boards,states,rows)):
                topo,hub,sham=inspect(g,s)
                info,peak,other=patches(g,s)
                m=examine(run,i,s,r[-40:],twins[i],hub,sham,peak,other)
                print(json.dumps(dict(seed=seed,body=NAMES[i],**topo,**info,metrics=m),
                                 allow_nan=False,sort_keys=True),flush=True)


if __name__=='__main__':
    trial(list(map(int,sys.argv[1:])))

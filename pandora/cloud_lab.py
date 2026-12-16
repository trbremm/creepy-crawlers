"""Run one offline comparison or the whole lab. Results are derived from local evidence."""
import argparse
from statistics import mean
from .hypercloud import Path, math, prepare, worker, gap, encode, save, trace, pulse, stats, simulated


def quiet(run,boards,start):
    out={}
    for name in ['soft','strong','fixed','isolated','previous','strong50']:
        dt=.05 if name=='strong50' else .1
        cut={'fixed':dict(fixedTime=True,fixedSpace=True),'isolated':dict(isolate=True),
             'previous':dict(bypass=True)}.get(name,{})
        b=boards['soft' if name=='soft' else 'strong']
        seq=pulse(dt=dt)
        rr=run(b,None,seq,rings=True,**cut)['rows']
        late=rr[-round(20/dt):]
        out[name]=dict(**stats(late),flips=late[-1]['flips']-late[0]['flips'],
            lag=mean(r['cloud']['lag'] for r in late),seconds=20,dt=dt)
    return out


def pair(run,boards,start):
    out={}
    b=boards['pair']
    for name,cut in [('paired',{}),('previous',dict(bypass=True)),('fixed',dict(fixedTime=True,fixedSpace=True))]:
        a,c=[run(b,None,pulse(s,seconds=31),**cut)['rows'] for s in [1,-1]]
        assert all(x['lateral']==-y['lateral'] and x['speed']==y['speed'] for x,y in zip(a,c))
        assert all(x['lateral']==0 for x in run(b,None,pulse(0,seconds=8),**cut)['rows'])
        out[name]=dict(mirror=True,tie=True,late=stats(a[-100:]),
            lateral_at_seconds=[round(a[i*10]['lateral'],6) for i in [1,2,5,10,20,30]],
            lateral_rms=math.sqrt(mean(x['lateral']**2 for x in a[-100:])))
    return out


def replay(run,boards,start):
    out={}
    for i in range(1,5):
        seq=trace(i)
        b=boards['strong']
        full=run(b,start,seq)['rows']
        result=dict(n=len(seq),max_lag=max(x['cloud']['lag'] for x in full),
                    max_radius=max(x['cloud']['radius'] for x in full))
        for key in ['fixedTime','fixedSpace','isolate','bypass']:
            ref=run(b,start,seq,**{key:True})['rows']
            angles=[gap(encode(x,0)[1],encode(y,0)[1]) for x,y in zip(full,ref)
                    if encode(x,0)[0] and encode(y,0)[0]]
            result[key]=dict(paired=len(angles),over45=sum(x>45 for x in angles))
        out[i]=result
    return out


def wall(run,boards,start):
    b=boards['pair']
    out={}
    # Present opposite lateral velocities for 1 s. The next 4 s are identical.
    histories=[run(b,None,pulse(s,seconds=5))['state'] for s in (1,-1,0)]
    assert histories[0]['left']==histories[1]['right'] and histories[0]['right']==histories[1]['left']
    def graft(h,mode):
        x=dict(histories[2]['left'],time=None,light=None)
        if mode=='all':return dict(h,time=None,light=None)
        if mode=='bend':x['bend']=h['bend']
        if mode=='sign':x['seams']=dict(x['seams'],sign=h['seams']['sign'])
        if mode=='shape':x['cloud']=dict(x['cloud'],stretch=h['cloud']['stretch'])
        return x
    for mode in ('neutral','all','bend','sign','shape'):
        initial={k:graft(v,mode) for k,v in histories[0].items()}
        # A controlled washout isolates elastic decay from rewriting.
        quiet=run(b,initial,pulse(0,seconds=10),freeze=True,bypass=True,rings=True)['rows']
        out[mode]=dict(quiet=[round(quiet[i]['lateral'],7) for i in [0,9,99]])
        cases=[('free',{}),('locked',dict(freeze=True))]
        if mode=='shape':
            cases.extend([('time_only',dict(fixedSpace=True)),('space_only',dict(fixedTime=True)),
                          ('neither',dict(fixedSpace=True,fixedTime=True))])
        for name,cut in cases:
            rr=simulated(run,b,cut,steps=60,initial=initial,wall=True)
            y=[r['pos'][1] for r in rr]
            out[mode][name]=[round(100*y[k],3) for k in (4,9,19,59)]
            if mode in ('all','shape') and name=='free':
                other={k:graft(v,mode) for k,v in histories[1].items()}
                mirror=simulated(run,b,cut,steps=60,initial=other,wall=True)
                assert all(abs(a['pos'][1]+c['pos'][1])<1e-10 for a,c in zip(rr,mirror))
                out[mode]['mirrored']=True
    return out


def transplant(run,boards,start):
    # Clear all packets in flight. Permute only which site owns which stretch.
    b=boards['strong']
    state=run(b,start,trace(1))['state']
    shape=state['cloud']['stretch']
    others=shape[1:]+shape[:1]
    states=[dict(state,time=None,light=None,cloud=dict(stretch=s,history=[])) for s in (shape,others)]
    seq=pulse(0,seconds=5)
    out={}
    for name,cut in [('time_only',dict(fixedSpace=True)),('space_only',dict(fixedTime=True)),
                     ('neither',dict(fixedTime=True,fixedSpace=True))]:
        a,c=[run(b,x,seq,lockShape=True,**cut)['rows'] for x in states]
        changed=[s['t'] for s,x,y in zip(seq,a,c) if encode(x,0)[:2]!=encode(y,0)[:2]]
        if name=='neither':assert not changed
        out[name]=dict(first_change=changed[0] if changed else None,commands_changed=len(changed))
    out['candidate_edges']=[sum(math.sqrt(d2)<2*b['cloud']['radius']+b['cloud']['dilation']*(s[i]+s[j])
        for i,pairs in enumerate(b['cloud']['pairs']) for j,d2 in pairs if j>i)
        for s in ([0]*len(shape),shape)]
    return out


def seed(run,boards,start):
    from .births import birth
    b=boards['pair']
    left,right=birth(b,0),birth(b,1)
    a=dict(left=left,right=right)
    mirror=dict(left=right,right=left)
    out={}
    for name,cut in [('cloud',{}),('previous',dict(bypass=True)),('fixed',dict(fixedTime=True,fixedSpace=True))]:
        seq=pulse(0,seconds=61)
        rr=run(b,a,seq,**cut)['rows']
        rev=run(b,mirror,seq,**cut)['rows']
        assert all(x['lateral']==-y['lateral'] and x['speed']==y['speed'] for x,y in zip(rr,rev))
        out[name]=dict(first_lateral=next((s['t'] for s,r in zip(seq,rr) if abs(r['lateral'])>.005),None),
                       max_lateral=max(abs(r['lateral']) for r in rr),late=stats(rr[-200:]))
    return out


def box(run,boards,start):
    out={}
    for name in ['previous','soft','strong','pair']:
        b=boards['strong' if name=='previous' else name]
        rr=simulated(run,b,dict(bypass=name=='previous'))
        out[name]=dict(travel=sum(r['speed']*.1 for r in rr),
            slow=sum(r['speed']<.01 and r['applied'][0]>0 for r in rr)/10,
            powered=sum(r['applied'][0]>0 for r in rr)/10,trace=rr)
    return out


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('folder',type=Path)
    tests=dict(quiet=quiet,pair=pair,replay=replay,box=box,seed=seed,transplant=transplant,wall=wall)
    parser.add_argument('--test',choices=tests)
    args=parser.parse_args()
    boards,start=prepare(args.folder)
    with worker('hypercloud') as run:
        for name,test in tests.items():
            if args.test and name!=args.test:continue
            result=test(run,boards,start)
            save(args.folder/(name+'.json'),result)
            for entry in result.values():
                if isinstance(entry,dict):entry.pop('trace',None)
            print(name,result,flush=True)


"""Post-life comparisons. No calls from a running creature."""
import gzip
import json
import sys
from pathlib import Path
import numpy as np

def load(root,name):
    return json.loads(gzip.decompress((root/(name+'.gz')).read_bytes()))

def windows(data):
    # Compare 200 ms snippets after removing the per-arm baseline.
    a=np.lib.stride_tricks.sliding_window_view(data,10,axis=0).copy()
    a-=a.mean(axis=2,keepdims=True)
    b=a.reshape(len(a),-1)
    return b/np.maximum(np.linalg.norm(b,axis=1,keepdims=True),1e-10)

def echoes(activity):
    rng=np.random.default_rng(413)
    out=[]
    for start in (375,1000):
        before=windows(activity[start-250:start])
        late=activity[start+45:start+125]
        def match(x):
            return float((windows(x)@before.T).max(axis=1).mean())
        # Preserve internal order within arms via independent circular shifts.
        null=[match(np.stack([np.roll(col,rng.integers(len(col))) for col in late.T],axis=1)) for _ in range(99)]
        out.append(dict(start=start,observed=match(late),shiftMedian=float(np.median(null)),
                        shift95=float(np.quantile(null,.95)),shuffled=match(rng.permutation(late))))
    return out

def report(root):
    kinds=['rich','quiet','chaotic','fixed']
    summary={}
    for k in kinds:
        def get(name):return load(root,k+'-'+name)
        bk=get('book')
        dry=load(root/'dry',k+'-book')['chapters']
        runs=get('forks')
        frames=[x for t in range(0,1250,125) for x in get('film'+str(t))]
        activity=np.array([[a[0][0] for a in f['nest']] for f in frames])
        assert all(i+1==f['t'] for i,f in enumerate(frames))
        assert runs['growth']['sham']['peak']==runs['dark']['doubleAddress']['peak']==0
        assert all(sum(x['births'])-sum(x['losses'])==sum(x['on']) for x in bk['chapters'])
        record=dict(genome=bk['genome'],chapters=bk['chapters'],dry=dry,forks=runs,quiet=echoes(activity),
                    bulbRms=float(np.mean(np.square([f['bulb'] for f in frames]))**.5),
                    highFraction=float(np.mean(np.abs([f['bulb'] for f in frames])>.95)))
        if k!='fixed':
            observed,cut=get('matched')
            assert observed[124::125]==[sum(x['on']) for x in bk['chapters']]
            record['sameTapeLocalCut']=cut[124::125]
        summary[k]=record
    assert len({v['genome'] for v in summary.values()})==1
    assert len({v['forks']['common']['naive'] for v in summary.values()})==1
    paths={k:load(root,'rich-path-'+k) for k in ['central','local','neither']}
    assert [r['hash'] for r in paths['neither']]==[r['hash'] for r in summary['rich']['dry']]
    summary['paths']=paths
    summary['join']=load(root,'rich-reunion')
    summary['background']={}
    for t in (250,1250):
        bouts=load(root,'rich-background'+str(t))
        summary['background'][str(t)]={m:{
            'end':a[-1],'lastSecondRadius':float(np.mean([f['radius'] for f in a[-50:]])),
            'sdTorque':float(np.std([f['torque'] for f in a])),
            'radiiEvery200ms':[r['radius'] for r in a[9::10]]} for m,a in bouts.items()}
    summary['ends']={}
    for mode in ('adult','transplant'):
        traces=[load(root,k+'-'+mode) for k in kinds]
        summary['ends'][mode]=[x[-1]['center'] for x in traces]
    (root/'childhood.json').write_text(json.dumps(summary,indent=1)+'\n',encoding='utf8')
    for k in kinds:
        v=summary[k]
        print(k,[(round(e['observed'],3),round(e['shift95'],3)) for e in v['quiet']],
              v['bulbRms'],v['highFraction'])
    print('All ten double-cut chapters equal the dry reference')
if __name__=='__main__':
    report(Path(sys.argv[1]))

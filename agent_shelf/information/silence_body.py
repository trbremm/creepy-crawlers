"""Run frozen gates with the #109 reader and #106 branch, asking on demand."""
import silence as s
from silence import b,vr,d,np,torch,json,HERE


def check(seed,params,stages,residents):
    selector = vr.load('hive_branch_s11')
    select = vr.cell(selector,b.deployment())
    branch = b.volume(selector,b.deployment())
    read = vr.reader(vr.cell(vr.load(f'hive_reader_s{seed}'),vr.basis()),select)
    value = s.gate({k:torch.Tensor(v) for k,v in params.items()})
    rows = vr.rows_for([('bud7','bud','bud70')])
    names,lines,bits,_ = zip(*rows)
    x = np.array(bits)
    values = np.array([[a[n.index(k)] for k in l] for n,l,a in zip(names,lines,bits)])
    index,_ = read(lines,values,[n[0] for n in names])
    assert np.array_equal(index,x[:,0])
    g = b.GENOME
    cache = {}
    out = {}
    for resident,choices in residents.items():
        stats = dict(cases=0,rescued=0,damage=0,avoidable_miss=0,redundant=0,
                     old_damage=0,wrong_question=0,wrong_action=0)
        trace = []
        for tick,proposals in stages:
            for cue in [0,1]:
                r,p = choices[2*cue+index],proposals[2*cue+index]
                features = np.stack([index,np.full_like(index,cue),r,p],axis=1)
                speak = value(features).argmax(1)
                chosen = select(speak,r,p)
                trees = [branch(i,(g[1],g[3],g[4]),(g[2],g[5],g[6])) for i in chosen]
                ask = tuple(n[t[0]-2] for n,t in zip(names,trees))
                if ask not in cache:
                    cache[ask] = read(lines,values,ask)[0]
                reply = cache[ask]
                act = np.array([branch(a,t[1:2],t[2:])[0] for a,t in zip(reply,trees)])
                # Scoring only, after the creature acts.
                want = x[:,0]^cue
                right = np.array([q==n[1+w] for q,n,w in zip(ask,names,want)])
                report = x[np.arange(len(x)),want+1]
                stats['cases'] += len(x)
                stats['rescued'] += int(((r!=want)&right).sum())
                stats['damage'] += int(((r==want)&~right).sum())
                stats['avoidable_miss'] += int(((p==want)&~right).sum())
                stats['redundant'] += int(((r==p)&(speak==1)).sum())
                stats['old_damage'] += int(((r==want)&~right).sum()) if cue==0 else 0
                stats['wrong_question'] += int((~right).sum())
                stats['wrong_action'] += int((act!=report).sum())
                assert np.array_equal(speak,speak[np.arange(len(x))^3])
                assert np.array_equal(act,1-act[np.arange(len(x))^3])
                # Fixed lines bud7=0 bud=0 bud70=1.
                trace.append([tick,cue,int(r[1]),int(p[1]),int(speak[1]),ask[1],int(act[1])])
        out[resident]=dict(stats=stats,trace=trace)
    return out


if __name__=='__main__':
    saved = json.loads((HERE/'silence.json').read_text())
    stages = [(t,p) for seed,j,t,p in s.histories() if seed==47 and j==463]
    layer = np.array(json.loads((HERE/'dormant_audit.json').read_text())['47'][0]['layer'])
    residents = {}
    for name,z in [('original',layer*0),('mature',layer.copy()),('missing4',layer.copy())]:
        if name=='missing4':
            z[4]=0
        residents[name]=(d.signal(z,d.geometry(47))>0).astype(int)
    out = {k:check(int(k),v['params'],stages,residents) for k,v in saved.items()}
    for k,data in out.items():
        print(k,[v['stats'] for v in data.values()])
    (HERE/'silence_body.json').write_text(json.dumps(out,indent=2))

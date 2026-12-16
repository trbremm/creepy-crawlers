"""One-birth developmental school for frozen Sprout. No writes to the parents."""
import argparse
import json
from pathlib import Path
import numpy as np
import torch
from sprout import ROOT, VOCAB, examples, load, complete

V = len(VOCAB)
SITES = np.array(list(np.ndindex(2,2,2,2)))  # speaker, query, token step, sibling
ROLES = ['first','last']
ROUNDS = 5


class Body:
    def __init__(self, seed):
        _, (_,a,b,self.join,_) = load(ROOT/'frozen', seed)
        self.branches = [a,b]
        self.pool = {}
        for tag, offsets in [('lesson',range(5)),('selection',[5]),('test',[6,7])]:
            for q, role in enumerate(ROLES):
                rows = examples(offsets, role)
                prompt = rows[:,:11]
                pred = complete(self.branches,self.join,prompt)
                # Cache the unmodified free-running prefix for inexpensive selection.
                x = torch.cat([prompt,pred[:,:1]],1)
                raw = torch.stack([m(x)[:,10:12] for m in self.branches],2)
                r = self.join.share(x)[:,10:12]
                weights = torch.cat([1-r,r],2)
                self.pool[tag,q] = (prompt,rows[:,11:13].numpy(),pred.numpy(),
                                    raw.argmax(-1).numpy(),weights.numpy(),raw.numpy())

    def run(self, speaker, q, graft, tag='test'):
        prompt, gold, old, *_ = self.pool[tag,q]
        if graft is None:
            return old
        site, scope, matrix = graft
        if not applies(site,scope,speaker,q):
            return old
        _,_,step,branch = site
        x = prompt
        for t in range(2):
            outputs = [m(x) for m in self.branches]
            if t==step:
                z = outputs[branch][:,-1]
                z += torch.from_numpy(matrix)[z.argmax(-1)]
            y = self.join(x,*outputs)[:,-1].argmax(-1,keepdim=True)
            x = torch.cat([x,y],1)
        return x[:,11:].numpy()


def applies(site,scope,s,q):
    return (not scope[0] or site[0]==s) and (not scope[1] or site[1]==q)


def prepare(body, seed, index, onset, stable, overlap=False):
    """Match the two histories through the first batch of changed feedback."""
    rng = np.random.default_rng(seed)
    speaker,query,step = np.unravel_index(index,(2,2,2))
    addr = (speaker,query,step)
    rival = (1-speaker,query,step) if overlap else (1-speaker,1-query,1-step)
    letters = np.r_[rng.permutation([0,2,3,4,5,6,7]),1]
    base = 6+8*step
    taught = letters[:6]+base
    shift = int(rng.integers(2,7))
    trans = np.arange(V)
    trans[base:base+8] = base+(np.arange(8)+shift)%8
    unseen = letters[6:]+base
    other = trans.copy()
    other[unseen] = trans[unseen[::-1]]
    records, stages = [], []
    for tick in range(ROUNDS):
        for s,q in np.ndindex(2,2):
            _, y, old, heads, mix, _ = body.pool['lesson',q]
            # Filter clean teaching scenes only. Test scenes are never filtered.
            ok = (y==old).all(1)
            key = step if (s,q)==addr[:2] or (overlap and q==query) else 1-step
            for j in rng.permutation(6):
                word = letters[j]+6+8*key
                k = rng.choice(np.flatnonzero(ok & (y[:,key]==word)))
                for t in range(2):
                    target = y[k,t]
                    a = (s,q,t)
                    if tick>=onset and a in (addr,rival):
                        offset = shift if a==addr and stable else 1+(shift-1+tick-onset)%7
                        target = 6+8*t+(target-6-8*t+offset)%8
                    records.append([s,q,t,*heads[k,t],old[k,t],target,*mix[k,t],tick])
        hist = np.array(records)
        features = []
        for s,q,t,b in SITES:
            local = hist[(hist[:,:3]==[s,q,t]).all(1)]
            errors = local[local[:,5]!=local[:,6]]
            x = errors[:,3+b]
            pairs = np.triu(x[:,None]==x[None,:],1)
            same = errors[:,6,None]==errors[:,6]
            features.append([1,(tick+1)/ROUNDS,len(x)/12,(pairs & same).sum()/6,
                             (pairs & ~same).sum()/6,local[:,7+b].mean(),
                             (local[:,3+b]==local[:,5]).mean()])
        stages.append((hist,np.asarray(features)))
    return dict(addr=addr,stages=stages,trans=trans,other=other,taught=taught,
                onset=onset,stable=stable)


def birth(g,world,calendar=None):
    for tick,(hist,f) in enumerate(world['stages']):
        bids = f @ g[:7]
        i = bids.argmax()
        if (calendar is None and bids[i]>0) or tick==calendar:
            return tick, SITES[i].copy(), hist
    return None


def teach(g, event, scramble=False, random_seed=None):
    if event is None:
        return None,0
    tick,site,h = event
    s,q,t,b = site
    signals = np.column_stack([np.ones(len(h)),h[:,0]==s,h[:,1]==q,h[:,2]==t,
                               h[:,5]!=h[:,6],h[:,9]==tick])
    chosen = h[signals @ g[7:13]>0].astype(int)
    if random_seed is not None:
        chosen = np.random.default_rng(random_seed).choice(h,len(chosen),replace=False).astype(int)
    # A linear association learned by the outer product of one-hot tokens.
    w = np.zeros((V,V),np.float32)
    y = chosen[:,6]
    if scramble:
        y = np.random.default_rng(909).permutation(y)
    np.add.at(w,(chosen[:,3+b],y),1.)
    w *= 24/np.maximum(1,w.sum(1,keepdims=True))
    return (site,g[13:15]>0,w),len(chosen)


def cached(body):
    values = []
    for s,q,t,b in SITES:
        _,y,old,heads,mix,raw = body.pool['selection',q]
        logits = (raw[:,t]*mix[:,t,:,None]).sum(1)
        values.append((y[:,t],old[:,t],heads[:,t,b],mix[:,t,b,None],logits))
    return values


def reward(g,world,cache):
    event = birth(g,world)
    if event is None:
        return 0.
    tick,site,_ = event
    graft,n = teach(g,event)
    _,scope,w = graft
    s,q,t,b = site
    # Compare one-step predictions with shared prefixes, including every spillover.
    gain = -.12 - .001*n
    for u,v in np.ndindex(2,2):
        if not applies(site,scope,u,v):
            continue
        y,old,x,strength,z = cache[8*u+4*v+2*t+b]
        new = (z+strength*w[x]).argmax(1)
        if world['stable'] and (u,v,t)==world['addr']:
            target = world['trans'][y]
            gain += ((new==target).mean()-(old==target).mean())*(ROUNDS+1-tick)/ROUNDS
        else:
            gain -= 2*((old==y)&(new!=y)).mean()
    return gain


def evolve(body,seed):
    worlds = [prepare(body,seed*100+i,i,i%2,stable) for i in range(8) for stable in (True,False)]
    cache = cached(body)
    rng = np.random.default_rng(seed)
    parents = [(0.,np.zeros(15))]
    progress = []
    for generation in range(28):
        candidates = []
        for k in range(24):
            g = rng.normal(size=15)
            if generation and k>=3:
                p = parents[rng.integers(len(parents))][1]
                g = p + g*(rng.random(15)<.28)*.65
            score = np.mean([reward(g,w,cache) for w in worlds])
            candidates.append((score,g))
        parents = sorted(parents+candidates,key=lambda x:-x[0])[:6]
        progress.append(parents[0][0])
    return parents[0][1],progress

def check(body,world,graft):
    s,q,t = world['addr']
    _,gold,old,*_ = body.pool['test',q]
    y = body.run(s,q,graft)
    target = gold.copy()
    target[:,t] = world['trans'][gold[:,t]]
    seen = np.isin(gold[:,t],world['taught'])
    exact = (y==target).all(1)
    alt = world['other'][gold[:,t]]
    lost = changed = 0
    for u,v in np.ndindex(2,2):
        if (u,v)==(s,q):
            continue
        _,truth,before,*_ = body.pool['test',v]
        after = body.run(u,v,graft)
        changed += (before!=after).any(1).sum()
        lost += ((before==truth).all(1)&(after!=truth).any(1)).sum()
    return dict(correct=exact[seen].sum(),total=seen.sum(),lost=lost,changed=changed,
                withheld=((y[:,t]==alt)[~seen].sum()+(y[:,t]==target[:,t])[~seen].sum()),
                withheld_total=2*(~seen).sum())


def supplied(body):
    w = prepare(body,121212,0,0,True)
    h = w['stages'][1][0]
    g = np.zeros(15)
    g[7:] = [-3.5,1,1,1,1,0,1,1]
    graft,_ = teach(g,(1,np.zeros(4,dtype=int),h))
    print('site check',check(body,w,None),check(body,w,graft),flush=True)


def trial(body,seed,g,i):
    onset = [2,0,1,2,1,2,0,1][i]
    stable,noise = [prepare(body,90000+seed*100+i,i,onset,k) for k in (True,False)]
    a,b = [w['stages'][-1][0] for w in (stable,noise)]
    assert np.array_equal(a[:,5]!=a[:,6],b[:,5]!=b[:,6])
    assert np.array_equal(stable['stages'][onset][0],noise['stages'][onset][0])
    event,decoy = birth(g,stable),birth(g,noise)
    graft,n = teach(g,event)
    row = dict(address=stable['addr'],onset=onset,when=None if event is None else event[0],
               site=None if event is None else event[1],lessons=n,
               noise_when=None if decoy is None else decoy[0],
               intact=check(body,stable,graft),none=check(body,stable,None))
    for k,label in [(2,'step'),(3,'branch')]:
        edit = None
        if graft is not None:
            site,scope,w = graft
            swapped = site.copy()
            swapped[k] ^= 1
            edit = (swapped,scope,w)
        row[label] = check(body,stable,edit)
    row['wide'] = check(body,stable,None if graft is None else (graft[0],[False,False],graft[2]))
    row['scramble'] = check(body,stable,teach(g,event,True)[0])
    row['calendar'] = check(body,stable,teach(g,birth(g,stable,3))[0])
    if graft is not None:
        row['matrix'] = np.argwhere(graft[2]>0).tolist()
        row['weights'] = graft[2][graft[2]>0].tolist()
    return row


def summary(data):
    for line in data:
        rows = line['trials']
        print(line['seed'],line['progress'][-1],np.round(line['genome'],2))
        print([(r['when'],r['noise_when'],r['lessons'],r['site']) for r in rows])
        for key in ['intact','none','scramble','branch','step','wide','calendar']:
            print(key,*[sum(r[key][m] for r in rows) for m in ['correct','total','lost','changed','withheld','withheld_total']])


if __name__=='__main__':
    torch.set_num_threads(1)
    p = argparse.ArgumentParser()
    p.add_argument('--train',type=Path)
    p.add_argument('--check-site',action='store_true')
    args = p.parse_args()
    if args.check_site:
        supplied(Body(29))
    else:
        path = args.train or ROOT/'development.json'
        if args.train:
            result = []
            for seed in (11,29,47):
                body = Body(seed)
                g,progress = evolve(body,seed)
                result.append(dict(seed=seed,genome=g,progress=progress,
                                   trials=[trial(body,seed,g,i) for i in range(8)]))
            with path.open('x') as out:
                json.dump(result,out,default=lambda x:x.tolist())
        data = json.loads(path.read_text())
        if not args.train:
            for line in data:
                seed = line['seed']
                body = Body(seed)
                rows = [trial(body,seed,np.array(line['genome']),i) for i in range(8)]
                assert json.loads(json.dumps(rows,default=lambda x:x.tolist()))==line['trials']
        summary(data)


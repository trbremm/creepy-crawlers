"""Grow a parallel neural residual on the index line of the working dialogue."""
import json
from pathlib import Path
import numpy as np
import volume_reader as vr

b = vr.b
N, K, CYCLES = 1024, 6, 64
MODES = ('dormant','strict','active','active_strict','redraw','unguarded')
# Cue-major order. Neither the old branch nor the gate sees the cue directly.
INPUT = np.array([[-1,-1],[1,-1],[-1,1],[1,1]])
OLD = INPUT[:,0]
FRESH = [('fern','fern_tip','fern_root'),('north7','north8','north9'),
         ('Axe','axe','AXE'),('rill','reed','rush')]


def geometry(seed):
    # Mean incoming distance basis over source and receiving patches.
    return b.links(np.random.default_rng(seed),1).mean(0)[:2]


def cells(genes,basis):
    # Seven radial coefficients, bias, signed output weight per channel.
    w = genes[...,:7] @ basis.T
    return np.tanh(w @ INPUT.T + genes[...,7:8])*genes[...,8:9]


def signal(layer,basis):
    return OLD + cells(layer,basis).sum(-2)


def assess(raw):
    bits = raw>0
    return (bits[:,0] == 0) & bits[:,1], bits[:,2].astype(int) + ~bits[:,3]


def evolve(seed,mode,audit=None):
    rng = np.random.default_rng(110000+seed)
    redraw = np.random.default_rng(111000+seed)
    basis = geometry(seed)
    pop = np.zeros((N,K,9))
    output = np.zeros((N,K,4))
    on = np.full(N,mode.startswith('active'))
    strict = 'strict' in mode
    score = np.zeros(N,int)
    lost = np.zeros(N,bool)
    born = np.zeros(N,int)
    first = np.zeros(N,int)
    hits = np.zeros(N,int)
    idx = np.arange(N)
    for t in range(1,9*CYCLES+1):
        attach = t%9==0
        if attach:
            if mode.startswith('active'):
                continue
            if mode=='redraw':
                trial = redraw.normal(size=pop.shape)*(pop[...,8:]!=0)
                values = cells(trial,basis)
                # Redraw only candidates still waiting to connect.
                raw = OLD + values.sum(1)
            else:
                raw = OLD + output.sum(1)
        else:
            slot = rng.integers(K,size=N)
            gene = rng.normal(size=(N,9))
            val = cells(gene,basis)
            raw = OLD + on[:,None]*(output.sum(1)-output[idx,slot]+val)
        valid, new = assess(raw)
        accept = (new>score) if strict else (new>=score)
        if mode!='unguarded':
            accept &= valid
        if attach:
            accept &= ~on
            if mode=='redraw':
                pop[accept] = trial[accept]
                output[accept] = values[accept]
            on |= accept
            first[accept] = t
            if audit is not None:
                assert mode=='dormant'
                for i in np.flatnonzero(accept & (new==2)):
                    audit.append(dict(lineage=int(i),switch=t,births=int(born[i]),
                                      layer=pop[i].tolist(),signals=raw[i].tolist()))
        else:
            born += (accept & ~on & (pop[idx,slot,8]==0))
            a = idx[accept]
            pop[a,slot[a]] = gene[a]
            output[a,slot[a]] = val[a]
        lost |= accept & ~valid
        score[accept] = new[accept]
        hits[(hits==0)&(score==2)&valid&accept] = t
    raw = OLD + on[:,None]*output.sum(1)
    valid,new = assess(raw)
    assert np.array_equal(new,score)
    assert mode=='unguarded' or not lost.any()
    ok = valid & (score==2)
    result = dict(both=int(ok.sum()),new_only=int((score==2).sum()),
                  ever_lost=int(lost.sum()),end_lost=int((~valid).sum()),
                  connected=int(on.sum()),direct=int((ok & (hits==first) & (first>0)).sum()),
                  by_cycle=[int(((hits>0)&(hits<=9*c)).sum()) for c in (1,8,32,64)])
    if not ok.any():
        return result,None
    i = int(np.flatnonzero(ok)[0])
    result.update(lineage=i,first_connect=int(first[i]),complete=int(hits[i]),births_off=int(born[i]))
    return result,pop[i]


def dialogue(seed,layer):
    selector = vr.load('hive_branch_s11')
    route = b.volume(selector,b.deployment())
    read = vr.reader(vr.cell(vr.load(f'hive_reader_s{seed}'),vr.basis()),
                     vr.cell(selector,b.deployment()))
    raw = signal(layer,geometry(seed))
    ablate = []
    for j in range(K):
        z = layer.copy()
        z[j] = 0
        ablate.append((signal(z,geometry(seed))>0).astype(int).tolist())
    out = dict(logits=raw.tolist(),lesions=ablate)
    for label,groups in [('old',b.d.doubt.GROUPS),('fresh',FRESH)]:
        names,lines,bits,_ = zip(*vr.rows_for(groups))
        values = np.array([[x[n.index(k)] for k in l] for n,l,x in zip(names,lines,bits)])
        x = np.array(bits)
        first,_ = read(lines,values,[n[0] for n in names])
        assert np.array_equal(first,x[:,0])
        g = b.GENOME
        reports = {}
        for arm,layer_now in [('grown',layer),('cut',layer*0)]:
            measures = []
            for cue in (0,1):
                # Lookup is just batching the four possible neural responses.
                routed = (signal(layer_now,geometry(seed)).reshape(2,2)[cue,first]>0)
                trees = [route(r,(g[1],g[3],g[4]),(g[2],g[5],g[6])) for r in routed]
                questions = [n[t[0]-2] for n,t in zip(names,trees)]
                second,_ = read(lines,values,questions)
                actions = [route(r,t[1:2],t[2:])[0] for r,t in zip(second,trees)]
                want = 1+(x[:,0]^cue)
                expected = x[np.arange(len(x)),want]
                right = np.array([q==n[w] for n,q,w in zip(names,questions,want)])
                exact = right & (second==expected) & (actions==expected)
                measures.append(dict(n=len(x),exact=int(exact.sum()),actions=int((actions==expected).sum())))
            reports[arm] = measures
        out[label] = reports
    return out


if __name__=='__main__':
    data = {}
    for seed in b.SEEDS:
        results = {}
        for mode in MODES:
            r,layer = evolve(seed,mode)
            results[mode] = r
            print(seed,mode,r['both'],r['direct'],r['ever_lost'],r['end_lost'],r['new_only'],flush=True)
            if mode=='dormant' and layer is not None:
                r['layer'] = layer.tolist()
                r['checks'] = dialogue(seed,layer)
        data[seed] = results
        Path(__file__).with_suffix('.json').write_text(json.dumps(data,indent=2))

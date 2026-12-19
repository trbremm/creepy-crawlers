"""From Cajal ff2342b2f, pandora/voronoi_onset.py. Change only source geometry."""
import json
from itertools import product

import numpy as np
import torch

from mendel.unary import Unary
from volumes.somatic_buds import Growing, LIMIT
from .surfaces import anatomy

ARMS = list(product((1, -1), (False, True), (0, -2, 2)))


def drive(delay, t, sign=1):
    return [int(t == max(0, delay)), sign * int(t == max(0, -delay))]


def roots(h, i):
    result = []
    for p in h.parents[i, :h.count[i]].tolist():
        result.append(p if p < h.n else result[(p-h.n)//2])
    return np.array(result)


def function(h, fresh, bands, energy):
    # One matched pair per delay. Leaves have identical spring strengths.
    pairs = []
    for i, mask in zip((1, 2), bands):
        parents = h.parents[i].tolist()
        used = {(p-h.n)//2 for p in parents if p >= h.n}
        r = roots(h, i)
        late = [j for j in range(LIMIT) if j not in used and h.when[i,j] > 24]
        age = h.t - h.when[i].numpy() + 1
        power = energy[i] / age
        def distance(pair):
            a, b = pair
            return abs(age[a]-age[b])/44 + abs(power[a]-power[b])/(power[a]+power[b]+1e-12)
        options = [(a,b) for a in late for b in late if mask[r[a]] and not mask[r[b]]]
        if not options:
            pairs.append(None)
            continue
        a,b = min(options, key=distance)
        pairs.append(dict(slots=[a,b], ages=age[[a,b]].tolist(),
                          power=power[[a,b]].tolist(), scores=[]))
    tests = list(product((1,2), (3,4), ('intact','band','other','bare'), (-1,1)))
    q = fresh(len(tests))
    for j,(i,lag,cut,direction) in enumerate(tests):
        if cut == 'bare':
            continue
        q.end[j].copy_(h.end[i])
        q.active[j].copy_(h.active[i])
        if cut != 'intact' and pairs[i-1]:
            slot = pairs[i-1]['slots'][int(cut == 'other')]
            q.active[j,h.n+2*slot:h.n+2*slot+2] = 0

    def replay():
        q.refresh()
        q.cold()
        frames = []
        for t in range(48):
            q.wave(torch.tensor([drive(lag*d,t) for _,lag,_,d in tests],dtype=torch.float32))
            frames.append(q.x[:,q.c.docks].clone())
        return torch.stack(frames,1).reshape(2,2,4,2,-1)

    waves = replay()
    # Cold inactive leaf springs stay at zero. Restore actual physical links.
    for j,(i,_,cut,_) in enumerate(tests):
        if cut != 'bare':
            q.active[j].copy_(h.active[i])
    restored = replay()
    assert torch.equal(restored[:,:,:3],waves[:,:,:1].expand_as(restored[:,:,:3]))
    norm = waves.norm(dim=-1,keepdim=True)
    assert norm.min() > 0
    unit = waves/norm
    sep = (unit[:,:,:,0]-unit[:,:,:,1]).norm(dim=-1)
    for j,p in enumerate(pairs):
        if p:
            p['scores'] = sep[j].tolist()
    return pairs


def trial(seed, axis=0, mirror=False, common=None):
    K,F,_,_ = anatomy()
    c = Unary(F)
    if axis:
        indices = np.argsort(c.centres[:,axis], kind='stable')
        F.fill(0)
        F[0,indices[:11]] = 1
        F[1,indices[-11:]] = 1
    if mirror:
        F = F[::-1].copy()
    c = Unary(F)
    n = len(K)
    valid = F.sum(0)==0
    def fresh(size):
        return Growing(c,K,F,seed,[c.read('|') for _ in range(size)],
                       np.zeros((size,n)),['tissue']*size)
    probe = fresh(2)
    frames = []
    for t in range(48):
        probe.wave(torch.eye(2)*float(t==0))
        frames.append(probe.x[:,:n].abs().numpy().copy())
    seen = np.stack(frames)>=.01
    if not seen.any(0)[:,valid].all():
        return dict(seed=seed, missing=int((~seen.any(0)[:,valid]).sum()))
    gap = seen.argmax(0)[0]-seen.argmax(0)[1]
    bands = [valid & (abs(gap+d)<=1) for d in (-2,2)]
    h = fresh(len(ARMS))
    onset = np.full((h.B,n),-1)
    energy = np.zeros((h.B,LIMIT))
    for t in range(144):
        if t==24:
            for j,(_,clear,_) in enumerate(ARMS):
                if clear:
                    assert torch.equal(h.accum[j],h.accum[j-3])
                    h.accum[j].zero_()
        h.wave(torch.tensor([drive(d,t%48,s) for s,_,d in ARMS],dtype=torch.float32))
        energy += h.x[:,n:].square().reshape(h.B,LIMIT,2).sum(2).numpy()
        emit = h.learn(torch.ones(h.B))
        hit = h.accum[:,:n].numpy()>=1
        for j in np.flatnonzero(emit.numpy()):
            p = int(h.parents[j,h.count[j]-1])
            if p<n:
                hit[j,p] = True
        onset[hit & (onset<0)] = t+1
        if t==23:
            early = [roots(h,j) for j in range(h.B)]
        if t>=24 and (h.count==LIMIT).all():
            break
    assert (h.count==LIMIT).all()
    rows = []
    for j,(s,clear,d) in enumerate(ARMS):
        if not d:
            continue
        base = j-(1 if d<0 else 2)
        band = bands[int(d>0)]
        ids = roots(h,j)
        assert np.array_equal(early[j],early[j-3 if clear else j])
        def stage(k):
            ordered = roots(h,k)
            m = len(early[k])
            return [m,int(band[ordered[:m]].sum()),int(band[ordered[m:]].sum())]
        rows.append(dict(sign=s,clear=clear,delay=d,live=stage(j),sync=stage(base),
                         filled=int(h.when[j,-1]),onset=onset[j,valid].tolist(),
                         order=ids.tolist(),times=h.when[j].tolist(),
                         sync_order=roots(h,base).tolist(),sync_times=h.when[base].tolist()))
    if common is not None:
        assert set(common) <= c.allowed
        c.docks = list(common)
    return dict(seed=seed,eligible=np.flatnonzero(valid).tolist(),
                bands=[np.flatnonzero(b).tolist() for b in bands],
                rows=rows,cuts=function(h,fresh,bands,energy))

def paired(record, reflection):
    assert record['seed'] == reflection['seed']
    if 'missing' in record:
        assert reflection == record
        return record
    assert record['eligible'] == reflection['eligible']
    assert record['bands'] == reflection['bands'][::-1]
    assert record['cuts'] == reflection['cuts'][::-1]
    for j,row in enumerate(record['rows']):
        other = reflection['rows'][j^1]
        assert dict(other,delay=-other['delay']) == row
    return record


def main():
    import hashlib
    torch.set_num_threads(1)
    original = []
    for seed in [543,544,545,*range(600,612)]:
        row = trial(seed)
        original.append(json.dumps(row,allow_nan=False)+'\n')
        if seed >= 600:
            packet = {}
            for axis,key in enumerate('xyz'):
                packet[key] = paired(row if not axis else trial(seed,axis),
                                     trial(seed,axis,True))
            print(json.dumps(packet,separators=(',',':'),allow_nan=False),flush=True)
    raw = ''.join(original).encode()
    digest = hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()
    # Git blob of Cajal's original, including the three development seeds.
    assert digest == '59475a3203bc68e667dad09b7c8cc415955c57a9', digest


if __name__ == '__main__':
    main()

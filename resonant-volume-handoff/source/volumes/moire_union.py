"""Compile arbitrary unions and audit the selected 1/16 stripes, 2-bin hole."""
from fractions import Fraction as Q

import numpy as np


def compile_mask(centers):
    return [int(any((i+c)%16 in (0,15) for c in centers)) for i in range(16)]


def intervals(a,b):
    # A and B have periods 1040 and 1024. Clip their open intervals to bins.
    out = [0]*16
    for k in range(65):
        l = 1040*k - 65*a
        first_period = (l+64*(b%16))//1024
        for m in (first_period,first_period+1):
            r = 1024*m - 64*(b%16)
            start, end = max(0,l,r), min(66560,l+65,r+64)
            if start < end:
                i = start//4160
                first = min(end,4160*(i+1))
                out[i] += first-start
                if first < end:
                    out[i+1] += end-first
    assert sum(out)==260
    return out


def grid():
    centers = ((np.arange(65536)[:,None] >> np.arange(16)) & 1).astype(np.int32)
    masks = (centers @ np.array([compile_mask([c]) for c in range(16)],dtype=np.int32)>0).astype(np.int32)
    wanted = np.array([centers[:,[(d+i)%16 for i in (-1,0,1)]].any(axis=1) for d in range(16)])
    print('distinct labels, masks',len(np.unique(np.packbits(wanted.T,axis=1),axis=0)),
          len(np.unique(np.packbits(masks,axis=1),axis=0)))
    for q in (0,-1,1):
        errors,lo,hi = 0,260,0
        for a in range(16):
            light = np.array(
                [intervals(a,Q(4*(a+d)+q,4)) for d in range(16)],dtype=np.int32) @ masks.T
            errors += int(np.sum((light>50)!=wanted))
            lo,hi = min(lo,light[wanted].min()),max(hi,light[~wanted].max())
        print('quarter steps, errors of 16777216, min yes, max no',q,errors,lo,hi)


def edge(t,a):
    # z >= 0, A=(64z+a) mod 16, A+z < t/64. Length in units of 1/4160.
    return sum(max(0,min(t-u,t+64*u)) for u in (16*k-a for k in range(6)))


def bound(t, high, continuous):
    phases = [Q(0),(-t)%16,t/64] if continuous else range(16)
    return (max if high else min)((edge(t,a),a) for a in phases)


def crossing(high, continuous):
    lo,hi = Q(0),Q(64)
    for _ in range(32):
        mid = (lo+hi)/2
        if bound(mid,high,continuous)[0] < 50:
            lo = mid
        else:
            hi = mid
    f,g = [bound(x,high,continuous)[0] for x in (lo,hi)]
    t = lo+(hi-lo)*(50-f)/(g-f)
    value,a = bound(t,high,continuous)
    assert value==50
    # Reflect the leakage region z < -1 around -1/2.
    j,a,i = (t/64,(1-a)%16,14) if high else (1-t/64,a,0)
    assert intervals(a,a+j)[i]==50
    print('continuous' if continuous else 'integer', 'leak' if high else 'miss',
          'tie shift',j,'phase',a,'bin',i)
    return j


if __name__ == '__main__':
    grid()
    for continuous in (False,True):
        for high in (False,True):
            crossing(high,continuous)
            print('quarter bound',bound(Q(16 if high else 48),high,continuous))



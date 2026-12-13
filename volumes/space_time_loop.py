"""Two rings, one contact. Leftmost bit is site zero. Python 3.10+."""
import argparse
from itertools import product

N = 8
ZERO = '0' * N
WORDS = [''.join(w) for w in product('01', repeat=N)]


def reflect(w, a):
    return ''.join(w[(a-i) % N] for i in range(N))


def move(w, seams):
    for a in seams:
        w = reflect(w, a)
    return w


def run(w, seams, detector='off'):
    a, b, d = w, ZERO, '0'
    states = [(a, b, d)]
    history = ''
    for tick in range(2*N):
        bit = a[0]
        if tick == 0:
            if detector == 'copy':
                d = bit
            elif detector == 'catch':
                d, bit = bit, d
        history += bit
        a, b = move(b[0]+a[1:], seams), move(bit+b[1:], seams)
        states.append((a, b, d))
    return history[:N], states


def turn(w, k):
    k %= N
    return w[k:] + w[:k]


def adjacent(w):
    return '11' in w+w[:1]


def audit():
    print('joins | histories | distinct B4 B8 | exact B8 with A empty | full return')
    for seams in [(), (0,), (0, 0), (0, 1), (0, -1), (0, 2)]:
        trials = [run(w, seams) for w in WORDS]
        for w, (h, r) in zip(WORDS, trials):
            assert all((a+b).count('1') == w.count('1') for a,b,_ in r)
            if len(seams) == 2:
                other, frames = run(reflect(w, 0), (0, -seams[1]))
                assert other == h
                assert frames == [(reflect(a,0), reflect(b,0), d) for a,b,d in r]
        print(seams, len({h for h,r in trials}),
              *(len({r[t][1] for h,r in trials}) for t in (4,8)),
              sum(r[8] == (ZERO,w,'0') for w,(_,r) in zip(WORDS,trials)),
              sum(r[16] == r[0] for _,r in trials))
    for w in ('10000000','01000000'):
        h,r = run(w, (0,2))
        print('stride 2', w, 'wire', h, 'B occupied at',
              [t for t,(_,b,_) in enumerate(r) if '1' in b])

    classes = {}
    ok = [0,0,0]
    for w in WORDS:
        h,r = run(w, (0,1))
        assert r[8][:2] == (ZERO,w)
        for k in range(N):
            seen = turn(h,k)
            classes.setdefault(min(turn(seen,j) for j in range(N)),set()).add(w)
            ok[0] += adjacent(seen) == adjacent(w)
            ok[1] += seen[0] == w[0]
            ok[2] += reflect(turn(seen,-k),0) == w
    print('rotation classes',len(classes),'ambiguous for site zero',
          sum(len({w[0] for w in group})>1 for group in classes.values()))
    print('of 2048 word/phase pairs: adjacent, first bit as site zero, corrected word',ok)
    for mode in ('off','copy','catch'):
        recorded = returned = 0
        for w in WORDS:
            _,r = run(w,(0,1),mode)
            a,b,d = r[-1]
            recorded += d == w[0]
            returned += (a,b) == (w,ZERO)
            if mode == 'copy':
                assert r == [(x,y,w[0] if t else '0') for t,(x,y,_) in
                             enumerate(run(w,(0,1))[1])]
            if mode == 'catch':
                assert (a,b,d) == ('0'+w[1:],ZERO,w[0])
        print(mode,'detector matches',recorded,'ring returns',returned,'of 256')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('word', nargs='?', default='10110001', choices=WORDS, metavar='BITS')
    p.add_argument('--stride', type=int, default=1)
    p.add_argument('--detector', choices=['off','copy','catch'], default='off')
    p.add_argument('--audit', action='store_true')
    args = p.parse_args()
    if args.audit:
        audit()
    h, frames = run(args.word,(0,args.stride),args.detector)
    print('tick  ring A    ring B    detector   first eight forward bits')
    for t,(a,b,d) in enumerate(frames):
        print(f'{t:4}  {a}  {b}  {d}          {h[:t]}')

"""One-way rings, event-written traces, frozen next-tick forecasts. Python 3.10+."""
from itertools import product
from math import lcm
import argparse

BANK = (5, 7, 11, 13)
HORIZON = 2*lcm(*BANK)


def step(field, seams):
    # Same copy as one_way_read.tap. Only a crossing changes polarity.
    out = [field[-1], *field[:-1]]
    for site in seams:
        out[site] *= -1
    return tuple(out)


def contacts(n, seams, origin, ticks, kick=0, shared=False, polarity=1):
    """Mark the packet's site and polarity at the cue. No time input to tap."""
    packet = tuple(polarity*int(i == origin) for i in range(n))
    trace = packet
    if kick:
        # Relabel sites after cue. This test uses plain rings.
        assert not seams
        packet = packet[-kick:] + packet[:-kick]
        if shared:
            trace = packet
    for _ in range(ticks):
        # Combinational one-step lookahead before the sensory sample arrives.
        nxt = step(packet, seams)
        yield sum(x*y for x,y in zip(trace,nxt))
        packet = nxt


def compile_bank(lengths, layout, ticks):
    # Independence permits factoring the Cartesian product of starting sites.
    rows = []
    for n in lengths:
        seams = layout.get(n, ())
        reference = tuple(contacts(n,seams,0,ticks))
        for site in range(n):
            for sign in (-1,1):
                # Signed transport has returned exactly after 2n local shifts.
                sample = tuple(contacts(n,seams,site,2*n,polarity=sign))
                assert sample == reference[:2*n]
        rows.append(reference)
    return list(zip(*rows))


def learn(second):
    # Parallel local latches. A return selects this tap. A positive return
    # additionally requires the original sign on subsequent meetings.
    return tuple(0 if not x else (1 if x>0 else -1) for x in second)


def fire(rule, row):
    return any(rule) and all(not r or (x!=0 if r<0 else x>0)
                             for r,x in zip(rule,row))


def score(alarms, period, start=0):
    hit = miss = false = 0
    for t,prediction in enumerate(alarms,start+1):
        truth = t%period==0
        hit += truth and prediction
        miss += truth and not prediction
        false += not truth and prediction
    return hit,miss,false


def evaluate(rows, period, second, start, horizon):
    rule = learn(rows[second-1])
    alarms = [fire(rule,row) for row in rows[start:start+horizon]]
    assert len(alarms)==horizon
    return rule,score(alarms,period,start),[start+i+1 for i,x in enumerate(alarms) if x][:5]


def audit():
    pair = compile_bank((5,7),{},HORIZON)
    for rule in [(1,0),(0,1),(1,1)]:
        print('35 origins',rule,score([fire(rule,r) for r in pair],35))
    counter=0
    alarm=[]
    for _ in pair:
        counter=(counter+1)%35
        alarm.append(counter==0)
    print('counter',score(alarm,35))
    for shared in (True,False):
        rows=zip(contacts(5,(),0,105,1,shared),contacts(7,(),0,105,1,shared))
        print('shared shift' if shared else 'packet shift',[i for i,r in enumerate(rows,1) if fire((1,1),r)])
    periods=(35,55,70,6,105,385,5005,10010)
    size=2*HORIZON
    plain=compile_bank(BANK,{},size)
    assert plain[69]==plain[5074] and 5075%70!=0
    for label,layout in [('plain',{}),('one',{5:(0,)}),('two',{5:(0,2)}),('swap',{7:(0,)})]:
        rows=plain if not layout else compile_bank(BANK,layout,size)
        assert all(tuple(map(abs,r))==p for r,p in zip(rows,plain))
        if label=='two':
            assert rows==plain
        print(label,'period, locks, (hits, misses, false), first alarms')
        for p in periods:
            start=max(70,p)
            rule,counts,first=evaluate(rows,p,p,start,HORIZON)
            print(p,rule,counts,first)
            if p in (35,55,385,5005):
                assert counts==(HORIZON//p,0,0)
        print('missed first repetition of 35',evaluate(rows,35,70,70,HORIZON))
        # Future evaluation over a whole common period including target.
        exact=[]
        for p in range(2,HORIZON+1):
            if HORIZON%p:
                continue
            rule=learn(rows[p-1])
            if all(fire(rule,row)==(t%p==0) for t,row in enumerate(rows[:HORIZON],1)):
                exact.append(p)
        print('exact divisors',len(exact),exact)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--period',type=int)
    parser.add_argument('--twist',type=int,choices=(0,*BANK),default=0)
    parser.add_argument('--skip',action='store_true',help='hide the first recurrence')
    args=parser.parse_args()
    if args.period is None:
        audit()
    else:
        p=args.period
        if not 2<=p<=HORIZON:
            parser.error('period must be 2..10010')
        second=p*(1+args.skip)
        rows=compile_bank(BANK,{args.twist:(0,)},second+HORIZON)
        print('locks, (hits, misses, false), first forecasts')
        print(evaluate(rows,p,second,second,HORIZON))

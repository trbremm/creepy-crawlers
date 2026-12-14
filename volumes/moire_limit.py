"""Find the exact common threshold limit, then replay opposite witnesses."""
from moire_union import bound, intervals, compile_mask, Q


def gap(j):
    return bound(64*(1-j),False,True)[0]-bound(64*j,True,True)[0]


def solve():
    lo,hi = Q(0),Q(1)
    for _ in range(32):
        m = (lo+hi)/2
        if gap(m)>0:
            lo=m
        else:
            hi=m
    j = lo+(hi-lo)*gap(lo)/(gap(lo)-gap(hi))
    assert gap(j)==0
    yes,a = bound(64*(1-j),False,True)
    no,b = bound(64*j,True,True)
    b = (1-b)%16
    print('limit',j,float(j),'threshold',yes,'fraction',yes/260)
    # Same aperture centered at 0. d=1 lights the right edge, d=-2 leaks.
    for sign in (1,-1):
        for d,phase in ((1,a),(-2,b)):
            if sign < 0:
                phase=(1-phase)%16
            readings=[]
            for drift in (j-Q(1,1000),j,j+Q(1,1000)):
                light=intervals(phase,phase+sign*(d+drift))
                readings.append(sum(x*h for x,h in zip(light,compile_mask([0]))))
            print('offset',sign*d,'A',phase,'light before, at, after',*readings)
            assert readings[1]==yes
            assert (readings[0]>yes)==(d==1)
            assert (readings[2]>yes)==(d!=1)
    return j,yes


if __name__=='__main__':
    solve()

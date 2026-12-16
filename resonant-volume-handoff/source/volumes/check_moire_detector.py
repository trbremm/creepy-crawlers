"""Count open subpixels directly, without interval or envelope formulas."""
import numpy as np
from moire_detector import detect, Q


def check(a,b,centers,den,expected):
    # Enumerate only subpixels on which sheet A is open.
    x = ((1040*den*np.arange(64)[:,None] + np.arange(65*den)
          - int(65*a*den)) % (66560*den)).ravel()
    assert (a*den)%1 == (b*den)%1 == 0
    x = x[(x+int(64*b*den))%(1024*den)<64*den]
    assert len(x)==260*den
    live = np.zeros(len(x),bool)
    for c in centers:
        live |= (x+(c+1)*4160*den)%(66560*den)<8320*den
    _,value,answer = detect(a,b,centers)
    assert Q(int(live.sum()),den)==value and answer==expected
    return value


for s in (1,-1):
    for d,a in ((1,Q(80,129)),(-2,Q(1))):
        if s<0:
            a=1-a
        assert check(a,a+s*(d+Q(49,129)),[0],129,False)==Q(4208,129)
print('4 exact collisions, ties rejected')
for centers in ([0,5,11],[1,6,12]):
    for d in range(16):
        for s in (-1,1):
            a=Q(5,8)
            check(a,a+d+s*Q(3,8),centers,8,any((d-c)%16 in (0,1,15) for c in centers))
print('64 asymmetric and edited decisions verified')

"""Direct tests of transient, confirmed, contradicted and expired writes."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from pandora.consolidation import setup,rebuild,Consolidator

_,board,shape,start = setup("memory")
base = np.array([[14.,31.],[12.,38.]])
cue = (2,base,1)


def fresh():
    return Consolidator(board,shape[1]-1,start,"confirm")


net = fresh()
original = net.predict(*cue)
target = original[0]+[4.,-2.]
net.observe(*cue,0,target)
np.testing.assert_array_equal(net.rest,start)
first = net.predict(*cue)-original
assert first[0,0]>0 and first[0,1]<0
np.testing.assert_allclose(first[1],0,atol=1e-12)
net.advance(3)
np.testing.assert_allclose(net.predict(*cue)-original,first/2,atol=1e-12)
net = rebuild(net,board)
net.advance(7)
np.testing.assert_array_equal(net.predict(*cue),original)
assert not net.pending

for delay in (1,9,10):
    net = fresh()
    net.observe(*cue,0,target)
    net.advance(delay)
    events = net.observe(*cue,0,target)
    net.advance(10)
    if delay<=9:
        assert all(e["agreed"] for e in events)
        np.testing.assert_allclose(net.predict(*cue)-original,first*2**(-delay/3),atol=1e-12)
    else:
        np.testing.assert_array_equal(net.rest,start)

for i,j,s,change in [(2,1,0,[-4.,2.]),(2,2,0,[4.,-2.]),(1,1,0,[4.,-2.]),(2,1,1,[4.,-2.])]:
    net = fresh()
    net.observe(*cue,0,target)
    net.advance()
    net.observe(i,base,j,s,(base+net.imagine(i,base,j))[s]+change)
    np.testing.assert_array_equal(net.rest,start)
    net.advance(10)
    np.testing.assert_array_equal(net.predict(*cue),original)

net = fresh()
net.observe(*cue,0,target)
net.advance()
events = net.observe(*cue,0,original[0]+[1.,2.])
assert events[0]["transfer"]==1. and events[1]["transfer"]==0.
assert len(net.pending)==1
net.advance(10)
assert not np.array_equal(net.rest,start)
print("Fade, silence, reload, confirmation, expiry, contradiction, address and component checks passed.")

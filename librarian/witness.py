"""Orient two late routes before the write. Tap the existing choice at readout."""
from functools import lru_cache

from .addresses import pick
from .grow import BASE, expand
from .late import register, teach
from .test import load, sg
from .value import equipment, transition


@lru_cache(maxsize=4)
def machine(orientation):
    m = load()
    rule,_ = teach(equipment()[0])
    original = register(rule,m)
    cells = {"swap":orientation}
    # u is the high bit of the presented cue. l and x are both known
    # prediction columns at indexing time. No later request enters the write.
    remap = {x:pick("swap",f"l{i}",x) for i,x in enumerate("abcd")}
    for j in range(3,9):
        other = j+3 if j<6 else j-3
        remap[f"p{j}"] = pick("swap",f"p{other}",f"p{j}")
    for key,expr in original["cells"].items():
        cells[key] = expand(expr,remap)
    names = original["inputs"]+["u","l0","l1","l2","l3"]
    p = sg.network(cells,names,BASE)
    start,step,_ = transition(p,names)
    return start,step,list(p["outputs"]),len(p["steps"])


def write(s,cue,orientation):
    assert cue in (1,3)
    start,step,outputs,_ = machine(orientation)
    (head,left),(_,right) = s.routes
    payload = tuple(int(b) for i in (head,left,right) for b in f"{i:03b}")
    state,_ = step(start,(1,*s.cols[right],*payload,0,0,cue>>1,*s.cols[left]))
    for _ in range(3):
        state,_ = step(state,(0,)*21)
    assert sum(map(len,state))==11

    def read(q):
        after,values = step(state,(0,)*14+(q>>1,q&1)+(0,)*5)
        assert after==state
        def value(key):
            return int(values[outputs.index(key)])
        def addr(prefix):
            return sum(value(f"{prefix}{i}")<<(2-i) for i in range(3))
        pair = (addr("r"),addr("out"))
        fired = value("alternate")
        assert fired==int(pair[1]==addr_backup(values,outputs))
        return pair,fired,int(q in s.execute(pair))
    return read


def addr_backup(values,outputs):
    return sum(int(values[outputs.index(f"r{i+6}")])<<(2-i) for i in range(3))

"""Trusted substrate for one priced write. A policy never sees targets or columns."""
from functools import lru_cache

from volumes.memory_classes import transition
from .addresses import compile_controller, develop, pick
from .grow import BASE, consumer, join, paths
from .late import register, runner, teach
from .test import load, qualify, sg, temporal


def single():
    names = ["write"]+[f"x{i}" for i in range(6)]
    cells = {f"r{i}":pick("write",f"x{i}","old") for i in range(6)}
    p = sg.network(cells,names,BASE)
    start,step,_ = transition(p,names)

    def store(pair):
        data = tuple(int(b) for addr in pair for b in f"{addr:03b}")
        state,_ = step(start,(1,*data))
        for _ in range(3):
            state,_ = step(state,(0,)*7)
        assert sum(map(len,state))==6
        return state

    def request(state,q):
        after,values = step(state,(0,)*7)
        assert after==state
        return tuple(int("".join(values[j:j+3]),2) for j in (0,3))
    return store,request


def compile_policy(code):
    p = sg.network(code,"uvp",BASE)
    state,step,_ = transition(p,"uvp")
    assert list(p["outputs"])==["retain","side"]

    def decide(cue,price):
        _,out = step(state,(cue>>1,cue&1,price))
        keep,side = map(int,out)
        return 2 if keep else side
    return decide,len(p["steps"])


@lru_cache(maxsize=1)
def equipment():
    m = load()
    gates = consumer()
    rule,_ = teach(gates)
    cut = dict(m,tree=join(m["split"],m["change"],[(0,1),(2,3),(0,0)]))
    controllers = [compile_controller(develop(v))[0] for v in (m,cut)]
    return gates,controllers,single(),runner(register(rule,m))[:2]


def territory(bg,mask,perm,addresses):
    bank = [qualify(temporal(bg^mask[i]),bg^mask[i])[0] for i in perm]
    raw = list(zip(*bank))
    return tuple(raw[i] for i in addresses)


class Shelf:
    def __init__(self,cols):
        self.cols = cols
        self.gates,writers,self.small,self.large = equipment()
        self.routes = tuple(tuple(writer(cols)) for writer in writers)
        (head,left),(other,right) = self.routes
        assert head==other and len({head,left,right})==3
        assert all(sum(x)!=2 for x in cols)
        # Environment assigns request frequencies to the three roles.
        def alone(i):
            c = cols[i]
            return c.index(1 if sum(c)==1 else 0)
        a,b,c = map(alone,(left,right,head))
        assert len({a,b,c})==3
        self.roles = (a,b,c,6-a-b-c)

    @lru_cache(maxsize=64)
    def write(self,action):
        # Cache only identical deterministic writes. No request argument.
        if action==2:
            (head,left),(_,right) = self.routes
            state = self.large[0](head,left,right,self.cols[right])
            assert sum(map(len,state))==11
            return state
        return self.small[0](self.routes[action])

    @lru_cache(maxsize=512)
    def execute(self,pair):
        indices = list(pair)+[i for i in range(8) if i not in pair]
        traces = paths(self.cols,indices,self.gates)
        assert all(len(t)<=2 for t in traces)
        return tuple(i for i,t in enumerate(traces) if t[-1][2]==(i,))

    @lru_cache(maxsize=256)
    def read(self,state,q):
        size = sum(map(len,state))
        assert size in (6,11)
        pair = (self.large if size==11 else self.small)[1](state,q)
        return pair,self.execute(pair)


def reward(won,prize,action,price):
    return int(won)*prize - (2+2*price if action==2 else 0)

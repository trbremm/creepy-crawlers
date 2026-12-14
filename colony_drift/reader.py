"""Compile a paired reader and bound what its input can reveal."""
from fractions import Fraction as F
from math import comb
from basis import language as L
from colony.method import GATES
from .votes import update, simulate

# Inputs are the two errors relative to a single committed forecast.
# On disagreement hold the direction and mark. On joint success clear
# the mark. On joint failure use either one vote or two (one toggle).
CELLS = {
    "swap": ["diff","old",["both",["both","a","b"],["either","~mark","~seen"]]],
    "mark": ["mux",["diff","a","b"],
             ["both","a",["mux","~seen",["flip","old"],"old"]],"old"],
    "seen": ["either","old",["diff","a","b"]]
}


def grow_reader():
    program = L.network(CELLS,["a","b"],GATES)
    def play(word):
        runner = L.engine.Runner.from_program(program)
        result = "000"
        for bits in word:
            values = runner.step([(slot,L.engine.value_as(v,t)) for (slot,t),v in
                                  zip(program["inputs"].values(),bits)])
            result = "".join(str(int(x)) for x in values)
        return result

    # Shortest histories from reset. No injection of hidden cell state.
    paths = {"000":[]}
    queue = ["000"]
    transitions = {}
    while queue:
        key = queue.pop(0)
        transitions[key] = {}
        for pair in L.rows(2):
            word = paths[key]+[pair]
            after = play(word)
            ref,seen = update(key[:2],int(key[2]),pair,"agree-split")
            assert after==ref+str(seen)
            transitions[key]["".join(map(str,pair))]=after
            if after not in paths:
                paths[after]=word
                queue.append(after)
    assert len(paths)==8
    return dict(cells=CELLS,gates=GATES,steps=len(program["steps"]),
                paths=paths,transitions=transitions)


def overlap(n):
    # All histories with any difference have zero mass under exact copying.
    # Among the others k counts shared rare events, independent of age coding.
    common = 0
    for k in range(n+1):
        p = F(7**(n-k),8**n)
        assert p*p<=p
        common += comb(n,k)*min(p,p*p)
    assert common==F(50,64)**n
    return float(common/2)


def qualify(votes, hist):
    reader=grow_reader()
    losses={}
    for name in ("shared","sync","independent","mixed"):
        counts = hist[name] if name!="mixed" else {
            k:hist["shared"][k]+hist["independent"][k] for k in hist["shared"]}
        values=[]
        for turn in (False,True):
            result=simulate(counts,"agree-split",turn,reader=reader["transitions"])
            assert result==votes["scores"][name+("-turn" if turn else "-same")]["agree-split"]
            values.append(result["loss"])
        losses[name]=sum(values)/2
        # Even knowing the regime and coupling can't foretell the next draw.
        assert losses[name] < 16+12
    return dict(reader=reader,mean=losses,
                minimumError={str(n):overlap(n) for n in (1,2,4,8,16,32)})

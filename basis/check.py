"""Run from root with python -m basis.check. All references are outside the search."""
import json
from itertools import product
from fractions import Fraction
from .build import BASE, ROOT, count, emit, flatten, promote
from .language import compile_bit, network, rows, run, search
from volumes import engine, memory_classes as memory
from language_shelf.clause import build
from transformer_shelf.channel import answers, WORLD

S, genes = promote()


def trace(p, samples):
    r = engine.Runner.from_program(p)
    for row in samples:
        assert set(row)==set(p["inputs"])
        x = r.step((slot,engine.value_as(row[k],typ)) for k,(slot,typ) in p["inputs"].items())
        yield dict(zip(p["outputs"],map(int,x)))


def store(data):
    return ["pick","w",data,"old"]


def roles(early):
    if early:
        cells = {"answer":store(["pick","q","b","a"])}
    else:
        cells = {"left":store("a"),"right":store("b"),"answer":["pick","q","right","left"]}
    p = network(cells,"abwq",S)
    p["outputs"] = {"answer":p["outputs"]["answer"]}
    return p


def future():
    late, early = roles(False), roles(True)
    roots, edges, _ = memory.explore({"early":early,"late":late},"abwq",
                                      [tuple(map(Fraction,x)) for x in rows(4)])
    classes = memory.refine(edges)
    sizes = {k:len({classes[s] for s in edges if s[0]==k}) for k in roots}
    assert sizes=={"early":2,"late":4}
    witness = memory.distinguish(edges,*roots.values())
    assert len(witness)==2
    # Compare against full clause entry, including voice orientation.
    samples = 0
    for a,b,passive,q,nextq in rows(5):
        cues = [dict(a=a^((a^b)*passive), b=b^((a^b)*passive), w=w,q=ask)
                for w,ask in [(1,q),(0,nextq)]]
        refs = [dict(first=a,last=b,passive=bool(passive),guard=0,stop=0,
                     write=bool(c["w"]),askTarget=bool(c["q"]),h0=0,h1=0,h2=0,p0=0,p1=1,p2=2)
                for c in cues]
        assert [x["answer"] for x in trace(late,cues)] == [x["who"] for x in trace(build(),refs)]
        samples += 2
    return dict(classes=sizes, shortest=[list(map(int,x)) for x in witness], ticks=samples)


def ripple(n):
    if type(n) is not int or not 1<=n<=8:
        raise ValueError("width 1..8")
    cells = {}
    carry = "pulse"
    for i in range(n):
        bit = f"b{i}"
        cells[bit] = ["xor","old",carry]
        # An enabled bit that just became zero carried.
        carry = f"c{i}"
        cells[carry] = ["pick",bit,0,cells[bit][2]]
    return cells


def clocks():
    latch = ["pick","r",0,["pick","s",1,"old"]]
    p = compile_bit(latch,"sr",S)
    for seq in product(list(rows(2)),repeat=5):
        v = False
        for (s,r),out in zip(seq,run(p,seq),strict=True):
            v = engine.OPS["latch"][2](v,s,r)
            assert out==v
    for d in (1,2,4):
        for first in (0,1):
            seq = [(first,0)]+[(0,0)]*(d+1)+[(1,1)]
            y = list(run(p,seq))
            assert y[-2]==first and seq[-2-d][0]==0 and y[-1]==0
    stats = {}
    for n in (1,2,4,8):
        cells = ripple(n)
        p = network(cells,["pulse"],S)
        seq = [dict(pulse=x) for x in [0,1]*(2**n)]
        v = 0
        for row,out in zip(seq,trace(p,seq),strict=True):
            v = (v+row["pulse"])%(2**n)
            assert v == sum(out[f"b{i}"]<<i for i in range(n))
        stats[n] = dict(ticks=len(seq),bytes=len(json.dumps(cells,separators=(",",":"))),
                        recipe_bytes=len(json.dumps(["ripple",n],separators=(",",":"))),steps=len(p["steps"]))
    return stats


def channel():
    # Withhold the three-register receiver until after generation.
    targets = list(zip(*map(answers,WORLD)))
    masks = [sum(b<<i for i,b in enumerate(col)) for col in targets]
    found,_ = search(S,"abc",2)
    cells = {f"q{i}":found[m][1] for i,m in enumerate(masks)}
    p = network(cells,"abc",S)
    assert [tuple(y.values()) for y in trace(p,[dict(zip("abc",x)) for x in WORLD])] == list(map(answers,WORLD))
    return cells


def builders():
    trees = [
        ["nand",["nand",["nand",["nand","a",["nand","a","b"]],["nand","b",["nand","a","b"]]],["nand",["nand",["nand","a",["nand","a","b"]],["nand","b",["nand","a","b"]]],"c"]],["nand","c",["nand",["nand",["nand","a",["nand","a","b"]],["nand","b",["nand","a","b"]]],"c"]]],
        ["xor",["xor","a","b"],"c"]]
    result = []
    for t,arm in zip(trees,[BASE,dict(BASE,xor=S["xor"])]):
        p = compile_bit(t,"abc",arm)
        flat = flatten(t,genes)
        ref = [sum(x)%2 for x in rows(3)]
        assert list(run(p,rows(3))) == list(run(compile_bit(flat,"abc",BASE),rows(3))) == ref
        result.append(dict(tree=t,calls=count(t),steps=len(p["steps"]),flat=count(flat)))
    return result


def memory_builders():
    result = []
    for tree,arm in [
        (["nand",["nand","q",["xor","a","b"]],["nand","old",["nand","q","q"]]],
         {k:v for k,v in S.items() if k!="pick"}),
        (["pick","q",["xor","a","b"],"old"],S),
    ]:
        p = compile_bit(tree,"abq",arm)
        flat = flatten(tree,genes)
        low = compile_bit(flat,"abq",BASE)
        for seq in product(list(rows(3)),repeat=4):
            expected = []
            state = 0
            for a,b,q in seq:
                if q:
                    state = int(a!=b)
                expected.append(state)
            assert list(run(p,seq)) == list(run(low,seq)) == expected
        result.append(dict(tree=tree,calls=count(tree),flat=count(flat),
                           steps=len(p["steps"]),flat_steps=len(low["steps"])))
    return result


def self_test():
    # Compatibility of compiler port tags, given the valid two-tag universe.
    eq = ["nand",1,["xor","a","b"]]
    p = compile_bit(eq,"ab",S)
    tags = ["scalar","flag"]
    for (x,y),ok in zip(rows(2),run(p,rows(2)),strict=True):
        op = ("add","latch")[y]
        args = ["@input"] + ([{"value":False}]*2 if y else [{"value":0}])
        mod = dict(inputs={"input":tags[x]},nodes={"g":dict(op=op,inputs=args)},
                   outputs={"out":dict(type=tags[y],source="g.out")})
        try:
            engine.Compiler(dict(version=1,entry="m",cases=[],modules={"m":mod})).build()
            actual = True
        except ValueError as ex:
            assert "expected" in str(ex)
            actual = False
        assert ok==actual
    # Interpret an arbitrary two-input gate supplied as four data bits.
    t = ["pick","x",["pick","y","d","c"],["pick","y","b","a"]]
    u = compile_bit(t,"abcdxy",S)
    assert list(run(u,rows(6))) == [r[2*r[4]+r[5]] for r in rows(6)]
    for bad in [["xor",0],["unknown",1],2,True,"unbound"]:
        try:
            compile_bit(bad,"ab",S)
        except ValueError:
            continue
        raise AssertionError(bad)
    return dict(compatible=eq,interpreter=t)


if __name__=="__main__":
    report = dict(memory_builders=memory_builders(),roles=future(),ripple=clocks(),channel=channel(),builders=builders(),compiler=self_test())
    print(report)
    emit("replay.json",report)

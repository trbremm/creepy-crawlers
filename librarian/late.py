"""One write, a quiet interval, then a late request. No target access at either port."""
import json
from itertools import permutations

from volumes.memory_classes import transition
from .addresses import compile_controller, develop, pick
from .grow import BASE, HERE, consumer, expand, join, paths, rows, save
from .test import load, qualify, sg


def teach(gates):
    # Synthetic school. Force a question, then ask a constant if needed.
    lessons = []
    for col in rows(4):
        cols = [col, (0,0,0,0)]
        for i,trace in enumerate(paths(cols,[0,1],gates)):
            features = tuple(gates[2][col[i],col[j]] for j in range(4) if j!=i)
            lessons.append((features, int(len(trace[0][2])==1)))
    rule = sg.extract(sg.infer(lessons,3),"uvw")
    return rule,lessons


def register(rule, m):
    # The alternate second column and addresses appear only at write time.
    names = ["write",*"abcd",*[f"p{i}" for i in range(9)],"hi","lo"]
    cells = {}
    for i,x in enumerate("abcd"):
        changes = [expand(m["split"],dict(a=x,b=y)) for y in "abcd" if y!=x]
        cells[f"is{i}"] = expand(rule["tree"],dict(zip("uvw",changes)))
    # Contract requires exactly one minority in this column.
    data = [f"p{i}" for i in range(9)] + [pick("is2",1,"is3"),pick("is1",1,"is3")]
    for j,value in enumerate(data):
        cells[f"r{j}"] = pick("write",value,"old")
    same = [expand(m["link"],dict(a=x,b=y)) for x,y in (("r9","hi"),("r10","lo"))]
    cells["alternate"] = pick(same[0],same[1],0)
    for i in range(3):
        cells[f"out{i}"] = pick("alternate",f"r{i+6}",f"r{i+3}")
    return dict(inputs=names,cells=cells,basis=BASE)


def runner(code):
    p = sg.network(code["cells"],code["inputs"],code["basis"])
    start,step,_ = transition(p,code["inputs"])
    signals = list(p["outputs"])

    def store(head,first,other,column):
        if len({head,first,other})!=3 or sum(column) not in (1,3):
            raise ValueError("need three distinct addresses and a singleton split")
        payload = tuple(int(b) for i in (head,first,other) for b in f"{i:03b}")
        state,_ = step(start,(1,*column,*payload,0,0))
        for _ in range(3):
            state,_ = step(state,(0,)*len(code["inputs"]))
        return state

    def request(state,q):
        after,values = step(state,(0,)*14+(q>>1,q&1))
        assert after==state
        def read(prefix):
            return sum(int(values[signals.index(f"{prefix}{i}")])<<(2-i) for i in range(3))
        return read("r"),read("out")

    return store,request,len(p["steps"])


def evaluate(cols,controllers,port,gates):
    normal,cut = [fn(cols) for fn in controllers]
    head,left = normal
    assert head==cut[0]
    right = cut[1]
    store,read = port
    held = store(head,left,right,cols[right])
    swapped = store(head,right,left,cols[right])
    wrong_tag = store(head,left,right,cols[left])

    def try_pair(pair):
        order = list(pair)+[i for i in range(8) if i not in pair]
        traces = paths(cols,order,gates)
        winners = [i for i,t in enumerate(traces) if tuple(t[-1][2])==(i,)]
        assert all(len(t)<=2 for t in traces)
        return dict(pair=pair,winners=winners,traces=traces)

    def test(route):
        trials = [try_pair(route(q)) for q in range(4)]
        return dict(served=[q for q,t in enumerate(trials) if q in t["winners"]],
                    total=sum(len(t["winners"]) for t in trials),trials=trials)

    controls = dict(disconnected=test(lambda q:read(held,0)),fixed_cut=test(lambda q:cut),
                    swapped=test(lambda q:read(swapped,q)),wrong_tag=test(lambda q:read(wrong_tag,q)),
                    late=test(lambda q:read(held,q)))
    assert controls["disconnected"]==test(lambda q:tuple(normal))
    assert controls["late"]==test(lambda q:read(store(head,left,right,cols[right]),q))
    all_fixed = [try_pair(pair) for pair in permutations(range(8),2)]
    best = max(len(t["winners"]) for t in all_fixed)
    possible = sorted(set(i for t in all_fixed for i in t["winners"]))
    assert all(sum(x)!=2 for x in cols)  # all fixed orders reduce to two addresses
    assert best==2 and controls["late"]["served"]==possible and len(possible)==3
    assert all(t["total"]==8 for t in controls.values())
    assert controls["swapped"]["served"]==controls["wrong_tag"]["served"]
    assert len(controls["swapped"]["served"])==1
    return dict(columns=cols,normal=normal,cut=cut,arms=controls,best_fixed=best,
                fixed_pairs=[(t["pair"],t["winners"]) for t in all_fixed])


def main():
    gates = consumer()
    m = load()
    rule,lessons = teach(gates)
    code = register(rule,m)
    store,read,cost = runner(code)
    broken = dict(m,tree=join(m["split"],m["change"],[(0,1),(2,3),(0,0)]))
    controllers = [compile_controller(develop(v))[0] for v in (m,broken)]
    lib = json.loads((HERE/"library.json").read_text())
    bank = [qualify(lib["cells"][str(n)],n)[0] for n in lib["groups"]["0"]]
    cols = list(zip(*bank))
    cols = cols[2:]+cols[:2]
    assert [list(c) for c in cols]==json.loads((HERE/"addresses.json").read_text())["witness"][1]
    fresh = [cols[i][::-1] for i in (4,0,2,1,3,6,7,5)]
    report = dict(rule=rule,lessons=lessons,genome=code,steps=cost)
    for key,case in (("witness",cols),("permutation",fresh)):
        r = evaluate(case,controllers,(store,read),gates)
        report[key] = r
        print(key,r["normal"],r["cut"],{k:t["served"] for k,t in r["arms"].items()})
    save(HERE/"late.json",report)
    print(rule,cost)


if __name__=="__main__":
    main()

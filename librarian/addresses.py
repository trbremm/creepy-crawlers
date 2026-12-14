"""Grow a bounded two-address controller from the inherited organs."""
from collections import Counter
import json
from itertools import permutations
from volumes.memory_classes import transition
from .grow import expand, paths, save, HERE, consumer
from .test import load, arms, layouts, shifted, score, sg, qualify


def pick(x,y,z):
    return ["pick",x,y,z]


def develop(m):
    # Fixed array of eight four-bit predictions. Two one-hot output masks.
    names = [f"x{i}{j}" for i in range(8) for j in range(4)]
    cells = {}
    def put(key,expr):
        cells[key] = expr
        return key

    def priority(flags,prefix):
        selected = []
        free = 1
        for i,flag in enumerate(flags):
            selected.append(put(f"{prefix}{i}",pick(free,flag,0)))
            free = put(f"{prefix}free{i}",pick(flag,0,free))
        return selected

    def detect(xs):
        return expand(m["tree"],dict(zip("abcd",xs)))

    xs = [names[i:i+4] for i in range(0,32,4)]
    useful = [put(f"u{i}",detect(x)) for i,x in enumerate(xs)]
    first = priority(useful,"first")
    head = []
    for j in range(4):
        wire = 0
        for sel,x in zip(first,xs):
            wire = pick(sel,x[j],wire)
        head.append(put(f"h{j}",wire))
    flags = []
    for i,x in enumerate(xs):
        relation = [expand(m["link"],dict(a=a,b=b)) for a,b in zip(head,x)]
        flags.append(put(f"ok{i}",pick(useful[i],detect(relation),0)))
    second = priority(flags,"second")
    return dict(inputs=names,cells=cells,basis=m["basis"],outputs=[first,second])


def compile_controller(code):
    p = sg.network(code["cells"],code["inputs"],code["basis"])
    state,step,_ = transition(p,code["inputs"])
    outputs = [[list(p["outputs"]).index(w) for w in block] for block in code["outputs"]]
    def choose(cols):
        _,out = step(state,tuple(b for x in cols for b in x))
        prefix = []
        for block in outputs:
            selected = [i for i,k in enumerate(block) if int(out[k])]
            assert len(selected)<=1
            prefix.extend(selected)
        assert len(set(prefix))==len(prefix)
        return prefix
    return choose,len(p["steps"])


def main():
    m = load()
    policies = arms(m)
    code = develop(m)
    choose,cost = compile_controller(code)
    save(HERE/"controller.json",code)
    assert choose([(0,)*4]*8)==[]
    for key in ("first","method","cut"):
        assert key in policies
    gates = consumer()
    lib = json.loads((HERE/"library.json").read_text())
    banks = {k:[qualify(lib["cells"][str(n)],n)[0] for n in group]
             for k,group in lib["groups"].items()}
    report = Counter()
    witness = None
    for key,cols in shifted(banks):
        layouts_by_name = dict(layouts(cols,policies))
        prefix = choose(cols)
        assert prefix==layouts_by_name["method"][:2]
        # Both arms execute the same circuit. Only its output binding changes.
        for arm,head in (("ordered",prefix),("rotated",[(i+1)%8 for i in prefix])):
            order = head+[i for i in range(8) if i not in head]
            result = paths(cols,order,gates)
            report[arm]+=sum(score(result))
        intact,cut = [score(paths(cols,layouts_by_name[k],gates)) for k in ("method","cut")]
        assert sum(intact)==sum(cut)
        if intact!=cut:
            report["changed"]+=1
            if witness is None:
                witness = [key,cols,prefix,layouts_by_name["cut"][:2],intact,cut]
        report["groups"]+=1
    # Truth oracle reads every address. No computational credit to Librarian.
    assert all(len(set(bank))==4 for bank in banks.values())
    baseline = list(zip(*banks["0"]))
    histogram = Counter()
    for perm in permutations(range(8)):
        cols = [baseline[i] for i in perm]
        idx = dict(layouts(cols,{k:policies[k] for k in ("method","cut")}))
        scores = [sum(score(paths(cols,i,gates))) for i in (range(8),idx["method"],idx["cut"])]
        histogram["".join(map(str,scores))]+=1
    result = dict(steps=cost,counts=report,witness=witness,all_orders=histogram)
    save(HERE/"addresses.json",result)
    print(result)


if __name__=="__main__":
    main()

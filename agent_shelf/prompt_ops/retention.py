"""Finite continuation contracts for #149. Run python -m agent_shelf.prompt_ops.retention."""
from collections import Counter
from itertools import product, combinations
import json

from .machine import HERE, program, run
from .surfaces import NAMES, cases

PAIRS = tuple(product(range(2), repeat=2))
PARITY = tuple(u ^ v for u,v in PAIRS)


def contract(messages, answers):
    """Compile the partial decoder or produce two incompatible rows."""
    table, first = {}, {}
    for i, (m, y) in enumerate(zip(messages, answers, strict=True)):
        if m in table and table[m] != y:
            return None, (first[m], i)
        first.setdefault(m, i)
        table[m] = y
    return table, None


def census():
    counts = Counter()
    for code in product(range(4), repeat=4):
        counts["maps"] += 1
        if contract(code, PARITY)[0] is None:
            continue
        counts["difference"] += 1
        # After resetting u to 0 the next difference is v.
        if contract(code, tuple(v for u,v in PAIRS))[0] is not None:
            counts["difference_and_reset"] += 1
        if len(set(code)) < 4:
            continue
        counts["both"] += 1
        exposed = any(tuple((c >> lane) & 1 for c in code) == PARITY for lane in (0,1))
        local = all(len({code[x] ^ code[x ^ bit] for x in range(4)}) == 1
                    and (code[0] ^ code[bit]) in (1,2) for bit in (1,2))
        counts["exposed"] += exposed
        counts["local"] += local
        counts["exposed_local"] += exposed and local
    return dict(counts)


def join(u, v, xor=int.__xor__):
    return u, xor(u,v)


def edit(message, action):
    u, d = message
    if action == "physical":
        return 1-u, d
    if action == "flip":
        return 1-u, 1-d
    if action == "reset":
        return 0, u ^ d
    raise ValueError(action)


def ceiling(messages, truth):
    """Best fixed binary table, chosen in hindsight, with no row metadata."""
    labels = sorted(set(messages))
    best = 0
    for values in product(range(2), repeat=len(labels)):
        decode = dict(zip(labels, values))
        best = max(best, sum(decode[x] == y for x,y in zip(messages,truth,strict=True)))
    return best


def read(group, scene, graph):
    env = run(graph,scene,group.split())["state"]
    return env["u"],env["v"]


def extend(group, scene, xor=int.__xor__, duplicate=False):
    """Keep the original ports and open an independent comparison path."""
    original = read(group,scene,program())
    extra = read(group,scene,program() if duplicate else program("last","last"))
    return (*original,xor(*extra))


def extension(group, scenes, truth, base):
    result = {}
    for duplicate in (True,False):
        packets = [extend(group,s,duplicate=duplicate) for s in scenes]
        book = sorted(set(packets))
        ids = [book.index(p) for p in packets]
        size = len(book)
        result["duplicate" if duplicate else "placed"] = dict(
            codebook=book, ids=ids,
            classes=size, bits=(size-1).bit_length(),
            recovered=sum(p[:2]==b for p,b in zip(packets,base)),
            correct=sum(p[2]==(a!=b) for p,(a,b,c) in zip(packets,truth)),
            split=contract(base,[p[2] for p in packets])[1])
    return result


def evaluate(pairs, base, truth):
    packets = [join(*p) for p in pairs]
    decoded = [join(*p) for p in packets]
    actual = [a ^ b for a,b,c in truth]
    correct = sum(d == y for (_,d),y in zip(packets,actual))
    single = [ceiling([p[k] for p in pairs],actual) for k in (0,1)]
    def same(reference):
        return [sum(x[k] == y[k] for x,y in zip(decoded,reference)) for k in (0,1)]
    return dict(single=single, joint=correct, oracle=ceiling(pairs,actual),
                recovered=sum(x==y for x,y in zip(decoded,pairs)),
                original=same(base), accurate=same(truth),
                changed_rows=sum(x!=y for x,y in zip(decoded,base)),
                correct_lost=[sum(x[k]==t[k]!=y[k] for x,y,t in zip(base,decoded,truth))
                              for k in (0,1)],
                strict_gain=correct>max(single) and decoded==base,
                truth_collision=contract(pairs,actual)[1])


def audit(group):
    rows = list(cases(group))
    truth, scenes = zip(*rows)
    def collect(graph):
        return [read(group,s,graph) for s in scenes]
    base = collect(program())
    ab = collect(program(shared=True))
    ba = collect(program(shared=True,reverse=True))
    menu = [(u,v,u^v,ab[i][1],ba[i][0]) for i,(u,v) in enumerate(base)]
    def example(i):
        return dict(row=i,scene=scenes[i],answers=menu[i])
    def split(equal_truth):
        for i,j in combinations(range(len(rows)),2):
            if equal_truth and truth[i] != truth[j]:
                continue
            if base[i]==base[j] and menu[i]!=menu[j]:
                return [example(i),example(j)]
    # Minimal deterministic message on this finite support, ignoring encoder cost.
    classes = list(dict.fromkeys(menu))
    ids = [classes.index(m) for m in menu]
    assert [classes[i] for i in ids] == menu
    arms = dict(isolated=base,last=collect(program("last","last")),
                middle=collect(program("middle","middle")),shared=ab)
    return dict(extension=extension(group,scenes,truth,base),
                scores={k:evaluate(v,base,truth) for k,v in arms.items()},
                classes=classes, ids=ids, bits=(len(classes)-1).bit_length(),
                same_world=split(True), split=split(False),
                continuations=[ceiling(base,[m[k] for m in menu]) for k in (3,4)])


def experiment():
    return dict(census=census(), groups={g:audit(g) for g in NAMES})


if __name__ == "__main__":
    report = experiment()
    (HERE/"retention.json").write_text(json.dumps(report,indent=2)+"\n")
    print(report["census"])
    for group,r in report["groups"].items():
        print(group, len(r["classes"]),r["bits"],r["continuations"],r["same_world"])
        print(r["extension"])
        for arm,s in r["scores"].items():
            print(arm,*s.values())

"""Two small schools. Only synthetic resettable two-input shelves enter here."""
from pathlib import Path
import json

from basis.language import rows, search, compile_bit, run, grammar
from scavenger import grow as sg
from scavenger.shelf import grow

HERE = Path(__file__).parent
BASE = sg.BASE
PINS = ((0,1),(2,3),(0,2))


def save(file, obj, prefix=""):
    data = prefix + json.dumps(obj, separators=(",",":")) + "\n"
    if file.exists() and file.read_text() != data:
        raise ValueError(f"{file} differs, preserve the original")
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(data, encoding="utf8", newline="\n")


def consumer():
    grow()  # upstream size, checkpoint hash and ancestry checks
    f = json.loads((sg.HERE/"v1.json").read_text())["frozen"]
    return {2:sg.compiled(f["pair"]), 4:sg.scores(f["genome"])[0]}


def phenotype(tree, names, basis=BASE):
    p = compile_bit(tree, names, basis)
    return dict(zip(rows(len(names)), run(p, rows(len(names))))), len(p["steps"])


def expand(tree, env):
    if isinstance(tree, list):
        return [tree[0], *(expand(t,env) for t in tree[1:])]
    return env.get(tree,tree)


def join(pair, test, pins=PINS):
    leaves = [expand(pair,dict(a="abcd"[i],b="abcd"[j])) for i,j in pins]
    return expand(test, dict(zip("uvw",leaves)))


def order(cols, useful, link=None):
    """Stable partition and one promotion. No access to target or replies."""
    first = sorted(range(len(cols)), key=lambda i:-useful[cols[i]])
    if link is None:
        return first
    head = cols[first[0]]
    def compatible(i):
        recoded = tuple(link[x,y] for x,y in zip(head,cols[i]))
        return useful[cols[i]] and useful[recoded]
    ranks = [compatible(i) for i in first[1:]]
    if any(ranks):
        first.insert(1,first.pop(1+ranks.index(1)))
    return first


def paths(cols, indices, gates):
    arranged = [cols[i] for i in indices]
    return [[(indices[i],y,left) for i,y,left in sg.trial(arranged,t.__getitem__,gates)]
            for t in zip(*arranged)]


def binary():
    bank, tries = search(BASE,"ab",3)
    assert len(bank)==16
    return [(tree,phenotype(tree,"ab")[0]) for _,tree,_ in bank.values()], tries


def develop():
    gates = consumer()
    bank, tries = binary()
    shelf = [tuple(t.values()) for _,t in bank]
    # Four distinct two-input programs per lesson.
    # Rotate through all possible columns, keeping the other three fixed.
    history, records = [], []
    for col in rows(4):
        cols = [col,(1,0,0,0),(0,1,0,0),(0,0,1,0)]
        ids = [shelf.index(t) for t in zip(*cols)]
        cols = list(zip(*(shelf[i] for i in ids)))
        traces = [sg.trial(cols,t.__getitem__,gates,[0]) for t in zip(*cols)]
        signals = tuple(gates[2][col[i],col[j]] for i,j in PINS)
        changed = any(len(p[0][2])<4 for p in traces)
        records.append((signals,changed))
        history.append([ids,cols,traces,signals,changed])
    observed = sg.infer(records,3)
    rule = sg.extract(observed,"uvw",3)
    pair = sg.extract("".join(map(str,gates[2].values())),"ab")
    tree = join(pair["tree"],rule["tree"])
    useful, steps = phenotype(tree,"abcd")
    assert list(useful.values()) == [int(y) for _,y in records]
    # Only one-hot columns, duplicates, inversions and constants during selection.
    hot = [(1,0,0,0),(0,1,0,0),(0,0,1,0)]
    lessons = []
    for extra in [*hot,*(tuple(1-b for b in t) for t in hot),(0,)*4,(1,)*4]:
        for pos in range(4):
            cols = hot.copy()
            cols.insert(pos,extra)
            ids = [shelf.index(t) for t in zip(*cols)]
            lessons.append((ids,list(zip(*(shelf[i] for i in ids)))))
    attempts = []
    for candidate,link in bank:
        trials = []
        wins = 0
        for ids,cols in lessons:
            layout = order(cols,useful,link)
            logs = paths(cols,layout,gates)
            wins += sum(len(t[-1][2])==1 for t in logs)
            trials.append([ids,layout,logs])
        attempts.append([wins,candidate,trials])
    best = max(a[0] for a in attempts)
    winners = [i for i,a in enumerate(attempts) if a[0]==best]
    selected,link = bank[winners[0]]
    words = dict(split=pair["observed"],change=observed,link="".join(map(str,link.values())))
    method = dict(basis=BASE, pins=PINS, split=pair["tree"], change=rule["tree"],
                  tree=tree, steps=steps, link=selected, language=grammar(words))
    save(HERE/"school.json",dict(bank=[t for t,_ in bank],tries=tries,first=history,
         records=records,rule=rule,attempts=attempts,winners=winners))
    save(HERE/"method.json",method)
    save(HERE.parent/"docs/librarian/genome.js",dict(tree=tree,link=selected),"window.LIBRARY=")
    print(method, [a[0] for a in attempts], winners)


if __name__=="__main__":
    develop()

"""Reproduce the finite search, emit tables and replay every promoted part."""
import json
from pathlib import Path
from .language import compile_bit, grammar, read, rows, run, search
from volumes.engine import OPS

ROOT = Path(__file__).parent
BASE = {"nand": "1110"}


def count(t):
    return 1 + sum(map(count, t[1:])) if isinstance(t, list) else 0


def emit(name, obj):
    (ROOT/name).write_text(json.dumps(obj, indent=2)+"\n", encoding="utf8")


def promote():
    shelf, genes = BASE.copy(), {}
    for name, ports, fn in [
        ("xor", "ab", lambda a,b: (a+b)%2),
        ("both", "ab", lambda a,b: a*b),
        ("pick", "abc", OPS["select"][2]),
    ]:
        n = len(ports)
        target = [int(fn(*x)) for x in rows(n)]
        mask = sum(v<<i for i,v in enumerate(target))
        found, tries = search(shelf, ports, 7, [mask])
        cost, t, first = found[mask]
        p = compile_bit(t, ports, shelf)
        assert p == compile_bit(json.loads(json.dumps(t)), ports, shelf)
        out = list(run(p, rows(n)))
        assert out == target == [read(t, dict(zip(ports,x)), shelf) for x in rows(n)]
        shelf[name] = "".join(map(str,out))
        genes[name] = dict(tree=t, calls=cost, first=first, layer_end=tries, steps=len(p["steps"]))
    return shelf, genes


def flatten(t, genes):
    if not isinstance(t,list):
        return t
    op, *args = t
    if op not in genes:
        return [op, *(flatten(x,genes) for x in args)]
    env = dict(zip("abc",args))

    def bind(x):
        if isinstance(x,list):
            return [x[0], *map(bind,x[1:])]
        return env.get(x,x)
    return flatten(bind(genes[op]["tree"]), genes)


def compare(shelf):
    arms = {"base": BASE, "selector": {"pick":shelf["pick"]},
            "algebra": {k:shelf[k] for k in ("both","xor")},
            "observed": {"route":"01010011","hold":"00101010"},
            "expanded": shelf}
    for drop in shelf:
        arms["without_"+drop] = {k:v for k,v in shelf.items() if k != drop}
    targets = {"route": OPS["select"][2], "reset": OPS["latch"][2],
               "sum": lambda a,b,c:(a+b+c)%2, "carry":lambda a,b,c:(a+b+c)//2,
               "grant":lambda a,b,c:a and not b and not c}
    result = {}
    for label, arm in arms.items():
        found, tries = search(arm,"abc",5)
        for mask, (_,tree,_) in found.items():
            program = compile_bit(tree,"abc",arm)
            assert list(run(program,rows(3))) == [(mask>>i)&1 for i in range(8)]
        record = dict(coverage=len(found), candidates=tries, shelf=arm, solutions={})
        for name, fn in targets.items():
            ref = [int(fn(*x)) for x in rows(3)]
            mask = sum(v<<i for i,v in enumerate(ref))
            if mask not in found:
                near = min(found, key=lambda x:(x^mask).bit_count())
                i = next(i for i in range(8) if ((near^mask)>>i)&1)
                record["solutions"][name] = dict(nearest=found[near][1], witness=list(rows(3))[i], expected=ref[i])
                continue
            cost, t, first = found[mask]
            p = compile_bit(t,"abc",arm)
            assert list(run(p,rows(3))) == ref
            record["solutions"][name] = dict(tree=t, calls=cost, first=first,
                steps=len(p["steps"]), operands=sum(len(s[2]) for s in p["steps"]))
        result[label] = record
    return result


if __name__ == "__main__":
    shelf, genes = promote()
    emit("grammar.json",grammar(shelf))
    emit("shelf.json",shelf)
    emit("ancestry.json", genes)
    (ROOT.parent/"docs/basis/shelf.js").write_text("globalThis.SHELF = "+json.dumps(shelf)+";\n",encoding="utf8")
    result = compare(shelf)
    emit("search.json",result)
    for k,r in result.items():
        print(k,r["coverage"],r["candidates"],*[x.get("calls","-") for x in r["solutions"].values()])
    for k in genes:
        t = flatten(genes[k]["tree"],genes)
        ports = "abc" if k=="pick" else "ab"
        p = compile_bit(t,ports,BASE)
        assert list(run(p,rows(len(ports)))) == list(map(int,shelf[k]))
        print(k,count(t),len(p["steps"]))

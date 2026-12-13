"""Frozen first-token history crossover and two-cell address interventions."""
import json
import sys
from itertools import product
from statistics import mean
from single import HOME, CUBE, infer
from mood import DELAYS

BITS = (0, 1)
ORDERS = ("01", "10")


def histories():
    for style, names in (("base", "XABC"), ("rename", "YPQR"), ("phrase", "XABC")):
        def ask(k):
            return f">>> print({k})\n" if style != "phrase" else f">>> print(int({k}))\n"

        def demo(a, b):
            return f">>> {names[0]} = {a}\n" + ask(names[0]) + b + "\n"

        def group(key, prefix):
            for x in CUBE:
                facts = "".join(f">>> {k} = {v}\n" for k, v in zip(names[1:], x))
                yield (style, key, x), prefix + facts + ask(names[2])

        yield from group("empty", "")
        for v in "01":
            yield from group("one"+v, demo(v, v))
        for a,b in product(ORDERS, repeat=2):
            yield from group((a,b), "".join(map(demo, a, b)))
        for end, delay in product("01", (0, 1, 4)):
            for a,b in [*product(ORDERS, repeat=2), ("01","00"), ("01","11")]:
                prefix = "".join(map(demo, a, b)) + demo(end, end)
                yield from group((end,delay,a,b), prefix + DELAYS[1]*delay)
        yield from group("reset", "")


def tapes():
    for x,y,h in CUBE:
        cells = [f">>> L = {x}\n", f">>> R = {y}\n"]
        head = f">>> H = {h}\n"
        yield ("send",x,y,h), "".join(cells) + head + ">>> print(H)\n"
        for order in (1,-1):
            prefix = "".join(cells[::order]) + head
            yield ("read",order,x,y,h), prefix + ">>> print([L, R][H])\n"
            yield ("direct",order,x,y,h), prefix + f">>> print({'LR'[h]})\n"


def index(cases, records):
    result = {}
    for (key,p), r in zip(cases, records, strict=True):
        if r["prompt"] != p or not r["logit"] or key in result:
            raise ValueError(key)
        result[key] = r
    return result


def bit(r):
    return int(r["logit"] > 0)


def crossover(data):
    report = {}
    for style in ("base","rename","phrase"):
        def rows(k):
            return [data[style,k,x] for x in CUBE]

        def stats(k):
            rs = rows(k)
            return dict(bias=mean(r["logit"] for r in rs),
                        B=mean((2*x[1]-1)*r["logit"] for x,r in zip(CUBE,rs)),
                        C=mean((2*x[2]-1)*r["logit"] for x,r in zip(CUBE,rs)),
                        mass=mean(r["p0"]+r["p1"] for r in rs),
                        forced="".join(str(bit(r)) for r in rs),
                        free=[r["top"] for r in rs])

        controls = {str(k):stats(k) for k in ["empty","one0","one1",*product(ORDERS,repeat=2),"reset"]}
        noise = max(abs(a["logit"]-b["logit"]) for a,b in zip(rows("empty"),rows("reset")))
        blocks = {}
        for e,d in product("01",(0,1,4)):
            cells = {a+b:stats((e,d,a,b)) for a,b in product(ORDERS, repeat=2)}
            lo,hi = [stats((e,d,"01",s)) for s in ("00","11")]
            u,v,w,z = [r["bias"] for r in cells.values()]
            p,q,r,s = [r["B"] for r in cells.values()]
            delta = hi["bias"]-lo["bias"]
            blocks[f"{e}/{d}"] = dict(assignment=(w+z-u-v)/2, printed=(v+z-u-w)/2,
                interaction=(u+z-v-w)/2, correct_B=(p+s-q-r)/2,
                first=(delta+v-u)/2, second=(delta+u-v)/2, cells=cells, extra=[lo,hi])
        report[style] = dict(noise=noise, controls=controls, blocks=blocks)
    return report


def trace(data):
    result = []
    for x,y,h in CUBE:
        tape = (x,y)
        sent = bit(data["send",x,y,h])
        for order,mode in product((1,-1),("sent","true","opposite")):
            a = dict(sent=sent,true=h,opposite=1-h)[mode]
            def read(t,i,kind="read"):
                return bit(data[kind,order,*t,i])
            for value in BITS:
                written = list(tape)
                written[a] = value
                after = read(written,1-a)
                stages = dict(address=a==h, read=read(tape,a)==tape[h],
                              write=written[h]==value and written[1-h]==tape[1-h],
                              move=1-a==1-h, next=after==tape[1-h])
                result.append(dict(state=[x,y,h], sent=sent, order=order, mode=mode,
                    address=a, lookup=tape[a], read=read(tape,a), direct=read(tape,a,"direct"),
                    value=value, written=written, moved=1-a, after=after, stages=stages,
                    first=next((k for k,v in stages.items() if not v),None)))
    return result


def score(raw):
    rows = raw["records"]
    n = len(list(histories()))
    return dict(history=crossover(index(histories(),rows[:n])), tape=trace(index(tapes(),rows[n:])))


if __name__ == "__main__":
    folder = HOME/sys.argv[1]
    if "--collect" in sys.argv:
        infer([p for _,p in [*histories(), *tapes()]], folder)
    print(json.dumps(score(json.loads((folder/"raw.json").read_text())), indent=2))

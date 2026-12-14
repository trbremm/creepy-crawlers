"""Frozen transfer harness. Independent reference functions stay outside grow."""
from itertools import combinations, product
from hashlib import sha256
import json
from .grow import HERE, BASE, assemble, compiled, scores, network, rows, trial
from .school import save
from volumes.memory_classes import transition

WORDS = list(rows(3))
EVAL = list(rows(6))


def answer(k, word):
    p,q,r = ((0,0)+word)[-3:]
    return (r,q,p,r ^ q,q ^ p,q & r,p | r,1-p)[k]


def stream(p, names, word):
    s, step, _ = transition(p,names)
    j = list(p["outputs"]).index("y")
    for x in word:
        s,out = step(s,(x,) if len(names)==1 else x)
        yield int(out[j])


def candidates(material):
    # The same public hypotheses. Macro availability changes the cost of their syntax.
    def diff(a,b):
        if "g9" in material:
            return ["g9",a,b]
        return ["pick",a,["pick",b,0,1],b]
    expr = ["x","~t","~u",diff("x","~t"),diff("~t","~u"),
            ["pick","~t","x",0],["pick","~u",1,"x"],["pick","~u",0,1]]
    return [dict(t="x",u="~t",y=y) for y in expr]


def build(material):
    genomes = candidates(material)
    ps = [network(g,"x",dict(BASE,**material)) for g in genomes]
    predictions = [[list(stream(p,"x",w))[-1] for p in ps] for w in WORDS]
    return dict(genomes=genomes, steps=[len(p["steps"]) for p in ps],
                predictions=predictions), ps


def grade(ps):
    return [[all(list(stream(p,"x",w)) == [answer(k,w[:i]) for i in range(1,7)]
                 for w in EVAL) for k in range(8)] for p in ps]


def evaluate(v):
    f = v["frozen"]
    split = compiled(f["pair"])
    full, cost = scores(f["genome"])
    copied,_ = scores(assemble(f["pair"],v["copy"]))
    method = {2:split,4:full}
    # Rotate observation labels by one at equal truth-table storage.
    shuffled = {n:dict(zip(m, list(m.values())[1:]+list(m.values())[:1]))
                for n,m in method.items()}
    arms = dict(zero={}, material={}, experienced=method, both=method, method=method,
                shuffled=shuffled, pair_only={2:split}, no_pair={4:full},
                copy={2:split,4:copied}, teacher={}, replay=method)
    bare, plain = build({})
    rich, stocked = build(v["shelf"]["gates"])
    assert bare["predictions"] == rich["predictions"]
    logs = {}
    groups = list(combinations(range(8),4))
    for arm, gates in arms.items():
        data = rich if arm in ("experienced","material","both","shuffled") else bare
        events = []
        for g in groups:
            cols = [tuple(row[k] for k in g) for row in data["predictions"]]
            for j,k in enumerate(g):
                forced = ()
                if arm == "replay":
                    donor = logs["method"][len(events)-j+(j+1)%4]
                    forced = [t[0] for t in donor]
                events.append(trial(cols,lambda i:answer(k,WORDS[i]),gates,forced,arm=="teacher"))
        logs[arm] = events
    # Judge only after all choices. Identical predictions alone do not qualify a genome.
    check = grade(plain)
    assert check == grade(stocked)
    summaries = {}
    for arm,events in logs.items():
        wins = errors = probes = 0
        for n,path in enumerate(events):
            probes += len(path)
            left = path[-1][-1]
            if len(left)==1:
                g = groups[n//4]
                if check[g[left[0]]][g[n%4]]:
                    wins += 1
                else:
                    errors += 1
        summaries[arm] = [wins, errors, probes]
    fixed = {}
    for i,j in combinations(range(8),2):
        wins = 0
        for g in groups:
            replies = [(answer(k,WORDS[i]),answer(k,WORDS[j])) for k in g]
            wins += sum(replies.count(y)==1 for y in replies)
        fixed[str(i)+str(j)] = wins
    # Counterexample. A withheld world matches a singleton on the purchased probes.
    false = []
    for g in groups:
        cols = [tuple(row[k] for k in g) for row in bare["predictions"]]
        for k in sorted(set(range(8))-set(g)):
            path = trial(cols,lambda i:answer(k,WORDS[i]),method)
            left = path[-1][-1]
            if len(left)==1:
                guess = g[left[0]]
                witness = next(w for w in WORDS if answer(k,w)!=answer(guess,w))
                false.append([g,k,path,guess,witness])
    return dict(summary=summaries, cost=cost, bare=bare, rich=rich, groups=groups,
                logs=logs, fixed=fixed, outside=false, agreement=check)


def independent(maker):
    shelf = {k:v["table"] for k,v in maker["gates"].items()}
    # Fresh builder received maker and the table convention only.
    a = dict(p=["split","a","b"],q=["split","c","d"],r=["split","a","c"],y=["ask","p","q","r"])
    b = dict(sample="a", y=["ask",0,"~sample","a"])
    first, second = network(a,"abcd",shelf), network(b,"a",shelf)
    assert list(stream(first,"abcd",rows(4))) == [int(sum(x)==2) for x in rows(4)]
    for w in EVAL:
        assert list(stream(second,"a",w)) == [int(y>x) for x,y in zip((0,)+w,w)]
    return [a,b]


if __name__ == "__main__":
    raw = (HERE/"v1.json").read_bytes().replace(b"\r\n", b"\n")
    assert sha256(raw).hexdigest()=="9037ee28b7b9d341161c0d91e83681f9e99c892d56ca0b06a684f65795ed8873"
    v = json.loads(raw)
    result = evaluate(v)
    result["builder"] = independent(v["maker"])
    save("transfer.json",result)
    print(result["summary"],max(result["fixed"].values()),len(result["outside"]))
    print(result["bare"]["steps"], result["rich"]["steps"], result["outside"][0])

"""Recheck costs, historical pair and the counterexample after the freeze."""
import json
from itertools import permutations, product
from .grow import HERE, BASE, compiled, assemble, scores, trial, propose, infer, extract, table, compile_bit
from .school import save
from .transfer import WORDS, answer


def audit():
    d = json.loads((HERE/"transfer.json").read_text())
    v = json.loads((HERE/"v1.json").read_text())
    f = v["frozen"]
    pair = compiled(f["pair"])
    cut = scores(assemble(f["pair"],f["rule"],("ab","cd","aa")))[0]
    intact = scores(f["genome"])[0]
    assert all(intact[x] == (sum(x)==2) for x in intact)
    assert [x for x in intact if intact[x]!=cut[x]] == [(0,0,1,1),(1,1,0,0)]
    assert d["logs"]["method"] == d["logs"]["teacher"] == d["logs"]["copy"]
    for i,path in enumerate(d["logs"]["method"]):
        g = d["groups"][i//4]
        live = list(range(4))
        for idx,y,reported in path:
            assert y == answer(g[i%4],WORDS[idx])
            live = [j for j in live if answer(g[j],WORDS[idx])==y]
            assert reported == live

    def tally(cols, gate):
        logs = [trial(cols, t.__getitem__, {2:pair,4:gate}) for t in zip(*cols)]
        return sum(len(log[-1][-1])==1 for log in logs)

    report = {}
    for label,gate in [("cut",cut),("intact",intact)]:
        counts = []
        for perm in permutations(range(4)):
            counts.append(sum(tally([tuple(answer(g[j],w) for j in perm) for w in WORDS],gate)
                              for g in d["groups"]))
        toy = [tuple(map(int,c)) for c in ("0000","0011","1000","0010")]
        report[label] = dict(permutations=counts, toy=tally(toy,gate))
    assert report["cut"]["toy"] == 0 and report["intact"]["toy"] == 4
    # Conflict must refuse an abstraction, a free port must exist, arity is bounded.
    for bad in (lambda:infer([(x,0) for x in pair]+[((0,0),1)],2),
                lambda:propose("0110","0110",2),lambda:extract("01","abcd")):
        try:
            bad()
        except ValueError:
            continue
        raise AssertionError("invalid input accepted")
    # Replay every product from dependencies. Hold off on adding any failed recipe.
    bank = dict(BASE)
    for r in v["shelf"]["attempts"]:
        if "tree" in r:
            assert table(compile_bit(r["tree"],r["inputs"],bank),len(r["inputs"])) == r["observed"]
            bank[r["port"]] = r["observed"]
    assert all(bank[k]==x for k,x in v["shelf"]["gates"].items())
    assert len(trial(list(product((0,1), repeat=2)),lambda i:0,{2:pair})[-1][-1])==1
    save("audit.json",report)
    print(report)


if __name__=="__main__":
    audit()

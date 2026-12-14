"""A new process receives only the two acquired output trees per seed."""
from hashlib import sha256
from itertools import permutations
import json

from .grow import HERE, save
from .value import Shelf, compile_policy, reward, territory

DIGEST = "87b8765d75d15b9aef9cc352b699b728ea83ef800645fe719ecdad2340a4eaf1"
MIX = ((22,5,10,3),(12,11,14,3),(5,22,10,3),(11,12,14,3))


def episode(shelf,action,price,mix):
    state = shelf.write(action)
    ledger = dict(net=0,hits=0,rent=0,n=0)
    routes = []
    for q,n in zip(shelf.roles,mix):
        pair,winners = shelf.read(state,q)
        routes.append([q,pair,winners])
        for prize in (5,15):
            value = reward(q in winners,prize,action,price)
            ledger["n"]+=n
            ledger["hits"]+=n*int(q in winners)
            ledger["rent"]+=n*(sum(map(len,state))-6)*(price+1)*2//5
            ledger["net"]+=n*value
    assert ledger["net"]==10*ledger["hits"]-ledger["rent"]
    return ledger,routes


def panel(shelf,checkpoint,reverse):
    mixes = MIX[::-1] if reverse else MIX
    keys = [(cue,price) for cue in range(4) for price in range(2)]
    def grade(choose):
        actions = [choose(u,p) for u,p in keys]
        ledger = [episode(shelf,a,p,mixes[u])[0] for a,(u,p) in zip(actions,keys)]
        return dict(actions=actions,**{k:sum(r[k] for r in ledger) for k in ledger[0]})

    child,steps = compile_policy(checkpoint["11"])
    result = {"clamped":grade(lambda u,p:child(0,p))}
    for seed,code in checkpoint.items():
        choose,_ = compile_policy(code)
        result[seed] = grade(choose)
    result["cut"] = grade(compile_policy(dict(checkpoint["11"],retain=0))[0])
    result["restored"] = grade(compile_policy(checkpoint["11"])[0])
    result["swapped"] = grade(lambda u,p:child(3-u,p))
    assert result["restored"]==result["11"]
    for a,name in enumerate(("intact_only","alternate_only","always_keep")):
        result[name] = grade(lambda u,p:a)

    # Reference choices know the exact test frequencies, never supplied to the child.
    table = [[episode(shelf,a,p,mixes[u])[0]["net"] for a in range(3)] for u,p in keys]
    for name,key in (("price_only",lambda u,p:p),("cue_only",lambda u,p:u),
                     ("optimal",lambda u,p:(u,p))):
        def oracle(u,p):
            subset = [r for r,k in zip(table,keys) if key(*k)==key(u,p)]
            return max(range(3),key=lambda a:sum(r[a] for r in subset))
        result[name] = grade(oracle)

    # No balanced column, so the first two addresses suffice for every fixed order.
    fixed = []
    for mix in mixes:
        options = []
        for pair in permutations(range(8),2):
            wins = shelf.execute(pair)
            count = sum(n for q,n in zip(shelf.roles,mix) if q in wins)
            options.append((count,pair))
        fixed.append(max(options))
    best = sum(n for n,_ in fixed)*2*2*10
    return dict(steps=steps,arms=result,best_fixed=best,pairs=fixed,action_returns=table)


def main():
    raw = (HERE/"value_genes.json").read_bytes().replace(b"\r\n",b"\n")
    if sha256(raw).hexdigest()!=DIGEST:
        raise ValueError("unrecognized method")
    genes = json.loads(raw)
    experiments = [
        (37,(0,80,1,128),(2,3,0,1),(0,7,3,4,1,2,6,5)),
        (197,(0,8,2,48),(1,0,3,2),(4,1,3,0,2,5,6,7))]
    report = []
    for spec in experiments:
        s = Shelf(territory(*spec))
        stable = panel(s,genes,False)
        reversed_cues = panel(s,genes,True)
        print(s.roles,s.routes,"fixed",stable["best_fixed"])
        for r in (stable,reversed_cues):
            print({k:v["net"] for k,v in r["arms"].items()})
        original = stable["arms"]["11"]
        repaired = reversed_cues["arms"]["swapped"]
        assert all(original[k]==repaired[k] for k in ("hits","net","rent","n"))
        assert original["actions"]==[repaired["actions"][i^6] for i in range(8)]
        report.append(dict(world=spec,columns=s.cols,roles=s.roles,routes=s.routes,
                           reads=[episode(s,a,0,MIX[0])[1] for a in range(3)],
                           stable=stable,reversed=reversed_cues))
    save(HERE/"value_transfer.json",dict(mix=MIX,tests=report))


if __name__=="__main__":
    main()

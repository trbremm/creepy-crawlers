"""Run from repository root with python -m symbiont.study."""
import json
from pathlib import Path
from itertools import product
from dataclasses import asdict, replace
from .core import Gene, HOSTS, grow, run, exchange, teach, calibrate

HERE = Path(__file__).parent
WEB = HERE.parent/"docs"
FRESH = list(product(((1,0),(1,1)), (1,0), (0,1), (3,7)))


def compare(host, gene, other, cases=FRESH):
    programs = {k:grow(v) for k,v in dict(
        compiled=gene, wrong=replace(gene,request_flip=not gene.request_flip),
        payload=replace(gene,reply_flip=not gene.reply_flip),
        removed=replace(gene,assist="never"), blank=replace(gene,retention=False),
        seed=replace(gene,reader="left"), exchanged=other, restored=gene,
        always=replace(gene,assist="always")).items()}
    rows = []
    for pair,raw,c,gap in cases:
        target = next(i for i in [0,1] if host.request(i)==raw)
        # Truth never enters read or host decision.
        truth = int(pair[target] != c)
        trials = {k:exchange(host,p,pair,target,c,gap) for k,p in programs.items()}
        direct = pair[raw ^ gene.request_flip] ^ gene.reply_flip
        patch = direct if raw == 0 else pair[raw]
        answers = {k:t["decision"] for k,t in trials.items()}
        answers.update(alone=host.decide(None,c), organ=trials["compiled"]["state"]["read"],
                       direct=host.decide(direct,c), patch=host.decide(patch,c),
                       repeated=host.decide(None,c,host.show(pair,target)),
                       raw_store=host.decide(pair[raw],c),
                       summary=host.decide(int(sum(pair)>0),c),
                       late=host.decide(None,c), unrelated=host.decide(1,c))
        rows.append(dict(pair=pair,raw=raw,target=target,private=c,gap=gap,truth=truth,
                         answers=answers,trace=trials["compiled"]))
    return rows


def score(rows):
    result = {}
    for k in rows[0]["answers"]:
        wins = harms = equal = unequal = 0
        for r in rows:
            ok = r["answers"][k] == r["truth"]
            base = r["answers"]["alone"] == r["truth"]
            wins += ok and not base
            harms += base and not ok
            if len(set(r["pair"])) == 1:
                equal += ok
            else:
                unequal += ok
        result[k] = [equal+unequal, equal, unequal, wins, harms]
    return result


def regulation(g):
    # All four tapes, each with a missing, correct or stale source.
    out = {}
    for policy in ("never","always","asked"):
        p = grow(replace(g,assist=policy))
        counts = dict(correct=0, sent=0, helped=0, hurt=0, unnecessary=0, missed=0, steps=0)
        for a,b,q,c,mode in product(range(2),range(2),range(2),range(2),range(3)):
            true = (a,b)[q]
            local = None if mode==0 else true
            pair = (1-a,1-b) if mode==2 else (a,b)
            r = exchange(HOSTS["A"],p,pair,q,c,3,local)
            ok = r["decision"] == (true ^ c)
            base = HOSTS["A"].decide(None,c,local)==(true ^ c)
            counts["correct"] += ok
            counts["sent"] += r["wire"] is not None
            counts["helped"] += ok and not base
            counts["hurt"] += base and not ok
            counts["unnecessary"] += base and ok and r["wire"] is not None
            counts["missed"] += not base and not ok
            counts["steps"] += r["steps"]
        out[policy] = counts
    return out


def replay(organ):
    archive = json.loads((WEB/"graft/recorded.json").read_text())
    scores = {}
    for r in archive["runs"]:
        if r["third"] is not None:
            continue
        d = r["d"]
        stream = [s["word"].strip() for s in r["steps"] if s["written"]]
        goal = ([r["base"]]*(d-1)+[r["accent"]])*3
        assert len(stream)==len(goal)
        scores.setdefault((r["base"],d),{})[r["arm"]] = int(stream==goal)
    policy = {d:int(s["rings"]>s["bare"]) for (base,d),s in scores.items() if base=="zip"}
    # Bank and within-bank request are supplied by the experimenter.
    periods = sorted(policy)
    values = [policy[d] for d in periods]+[0]
    p = grow(organ)
    rows = []
    for (base,d),s in scores.items():
        bank,q = divmod(periods.index(d),2)
        pair = values[2*bank:2*bank+2]
        call = run(p,pair,q)["read"]
        assert call == policy[d]
        rows.append(dict(base=base,d=d,bank=bank,pair=pair,query=q,train=base=="zip",**s,call=call,
                         chosen=s["rings" if call else "bare"]))
    test = [r for r in rows if not r["train"]]
    folds = {}
    for teacher in [r for r in rows if r["d"]==13]:
        others = [r for r in rows if r["d"]==13 and r is not teacher]
        key = "rings" if teacher["rings"] > teacher["bare"] else "bare"
        folds[teacher["base"]] = dict(calls=2*int(key=="rings"),
            correct=sum(r[key] for r in others),always=sum(r["rings"] for r in others),
            never=sum(r["bare"] for r in others))
    return dict(rows=rows,folds13=folds,test={k:sum(r[k] for r in test)
                               for k in ("bare","rings","scrambled","call","chosen")})


def main():
    first = exchange(HOSTS["A"],grow(Gene(reader="opposite")),(1,0),1,0,3)
    assert first["decision"] != 0
    organ, teaching = teach(HOSTS["A"])
    frozen = {}
    profiles = {}
    for name,h in HOSTS.items():
        frozen[name], profiles[name] = calibrate(h,organ)
    genomes = {k:asdict(g) for k,g in frozen.items()}
    snapshot = json.dumps(genomes,sort_keys=True)
    records = {k:compare(h,frozen[k],frozen["B" if k=="A" else "A"]) for k,h in HOSTS.items()}
    scores = {k:score(v) for k,v in records.items()}
    for s in scores.values():
        assert s["compiled"] == s["direct"] == s["restored"] == [16,8,8,12,0]
        assert s["wrong"][:3] == [8,8,0] and s["payload"][0] == 0
    assert snapshot == json.dumps({k:asdict(g) for k,g in frozen.items()},sort_keys=True)
    detached = [run(grow(organ),pair,q,5)["read"] for pair,q in product(((1,0),(1,1)),(0,1))]
    assert detached == [1,0,1,1]
    balanced = {k:score(compare(h,frozen[k],frozen["A"],product(
        list(product(range(2),repeat=2)),range(2),range(2),(3,7)))) for k,h in HOSTS.items()}
    result = dict(balanced=balanced,first=first,teaching=teaching,profiles=profiles,frozen=genomes,
                  detached=detached,columns=["correct","equal","unequal","wins","harms"],
                  scores=scores,regulation=regulation(frozen["A"]),gpt2=replay(organ),records=records)
    print(scores["B"],result["regulation"],result["gpt2"]["test"])
    (HERE/"evidence.json").write_text(json.dumps(result,indent=2)+"\n")
    library = {k+str(int(memory))+policy:grow(replace(g,retention=memory,assist=policy))
               for k,g in frozen.items() for memory in (True,False)
               for policy in ("asked","always","never")}
    (WEB/"symbiont").mkdir(exist_ok=True)
    (WEB/"symbiont"/"frozen.js").write_text("const frozen = "+json.dumps(dict(
        genomes=genomes,programs=library,profiles=profiles,scores=scores,
        replay=result["gpt2"]["test"]),separators=(",",":"))+";\n")


if __name__ == "__main__":
    main()

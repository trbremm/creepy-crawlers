"""Score frozen prompts. No gradient, sampling or free text grading."""
from itertools import product
from collections import Counter
import json
from .diagnosis import diagnosis
from .machine import HERE, records, program, run, REVIEW
from .surfaces import NAMES, CUBE, cases, facts, ask, wire


def choice(p):
    return int(records()[p]["logit"] > 0)


def score(group, nodes, selector=None):
    rows = []
    cost = top = 0
    for (a,b,c), s in cases(group):
        out = run(nodes, s, group.split(), selector=selector)
        bits = out["state"]
        u,v = bits["u"],bits["v"]
        y = int(out["answer"] == "challenge")
        rows.append((a,b,c,u,v,y))
        for p in out["prompts"]:
            cost += records()[p]["length"]
            top += records()[p]["top"] in ("0","1")
    counts = Counter((u,v,a^b) for a,b,c,u,v,y in rows)
    # Pair ceiling for one decoder over the whole group without order access.
    return dict(false_alarms=sum(y for a,b,c,u,v,y in rows if a==b),
                detections=sum(y for a,b,c,u,v,y in rows if a!=b),
                correct=sum(y == (a!=b) for a,b,c,u,v,y in rows),
                left=sum(a==u for a,b,c,u,v,y in rows),
                right=sum(b==v for a,b,c,u,v,y in rows),
                both=sum((a,b)==(u,v) for a,b,c,u,v,y in rows),
                double=sum(a!=u and b!=v for a,b,c,u,v,y in rows),
                ceiling=sum(max(counts[u,v,0],counts[u,v,1]) for u,v in product(range(2),repeat=2)),
                noise_flips=sum(r[3:5]!=t[3:5] for i,(r,t) in enumerate(zip(rows,rows[6:])) if i//6%2==0),
                tokens=cost, digit_top=top,
                outputs="".join(str(r[-1]) for r in rows),
                messages="".join(str(2*r[3]+r[4]) for r in rows))


def controls(group):
    a,b,c = group.split()
    prompts = {}
    def add(key,p):
        prompts.setdefault(key,[]).append(p)
    for _,s in cases(group):
        for key,expr in dict(A=a,B=b,C=c,neutral="0",direct=f"{a} ^ {b}",
                reverse=f"{b} ^ {a}",paraphrase=f"int({a} != {b})",wrong=f"{a} ^ {c}",
                cancel=f"{a} ^ {a}",flat=f"{a} ^ {a} ^ {b}",
                right=f"{a} ^ ({a} ^ {b})",left=f"({a} ^ {a}) ^ {b}",
                parentheses=f"({a})").items():
            add(key,ask(s,expr))
        add("empty",facts(s))
        add("bare",facts(s)+f">>> {a}\n")
        for bit in (0,1):
            add("force"+str(bit),ask(s,a)+f"{bit}\n"+ask([],b))
        add("repeat",ask(s,a)+str(choice(ask(s,a)))+"\n"+ask([],a))
    out = {}
    for key,ps in prompts.items():
        ys = list(map(choice,ps))
        out[key] = dict(outputs="".join(map(str,ys)),tokens=sum(records()[p]["length"] for p in ps),
                        top=sum(records()[p]["top"] in ("0","1") for p in ps))
        for label,target in dict(A=lambda a,b,c:a,B=lambda a,b,c:b,C=lambda a,b,c:c,
                                 difference=lambda a,b,c:a!=b,zero=lambda *x:0).items():
            out[key][label] = sum(y==target(*bits) for y,(bits,s) in zip(ys,cases(group)))
    return out


def audit(group, arms):
    """Challenge the optimizer's candidate on its own stated transfer claim."""
    base, child = arms["isolated"], arms["child"]
    losses, gains = [], []
    for i, ((a,b,_), scene) in enumerate(cases(group)):
        before, after = (int(row["outputs"][i]) for row in (base,child))
        if before != after:
            target = losses if before == (a!=b) else gains
            target.append(dict(scene=list(map(list,scene)), before=before, after=after,
                               expected=int(a!=b)))
    return dict(gains=len(gains), losses=len(losses), first_loss=next(iter(losses),None),
                improved=len(gains)>len(losses))


def experiment():
    positions = ["keep","first","middle","last"]
    search = {p+" "+q:score(NAMES[0],program(p,q)) for p,q in product(positions,repeat=2)}
    winner = max(search,key=lambda k:(search[k]["both"],search[k]["correct"],-search[k]["tokens"]))
    child = program(*winner.split())
    bare = program("last","last")
    bare[2][-1] = bare[3][-1] = "bare"
    wrong = program("last","last")
    wrong[1][3] = "noise"
    arms = dict(isolated=program(),swap=program(reverse=True),shared=program(shared=True),
                sharedBA=program(shared=True,reverse=True),first=program("first","first"),
                onlyA=program("last"),onlyB=program("keep","last"),review=REVIEW,
                child=child,wrongPlace=wrong,bare=bare,smol=program("last","last","smol"),
                literal=program("last","last","literal"))
    result = dict(search=search,winner=winner,child=child,groups={})
    for group in NAMES:
        result["groups"][group] = dict(controls=controls(group),
            arms={k:score(group,v) for k,v in arms.items()})
        data = result["groups"][group]
        data["diagnosis"] = diagnosis(group, data)
        data["audit"] = audit(group,data["arms"])
    result["transfer_pass"] = all(result["groups"][g]["audit"]["improved"] for g in NAMES[1:])
    pair = json.loads((HERE.parent/"information/report.json").read_text())["pair"]
    result["wire"] = dict(qwen=pair["qwen_wire"],
        smol=[choice(wire(u,v)) for u,v in product(range(2),repeat=2)],
        literal=[choice(ask([],f"{u} ^ {v}")) for u,v in product(range(2),repeat=2)])
    q = pair["qwen_direct"]
    sm = result["groups"][NAMES[0]]["arms"]["review"]["messages"][::6]
    result["archive"] = dict(qwen=q,smol=sm)
    for name,pairs in dict(qwen=[r[:2] for r in q],smol=[divmod(int(m),2) for m in sm],
                          mixed=[(r[0],int(m)%2) for r,m in zip(q,sm)]).items():
        result["archive"][name+"_scores"] = {k:sum(table[2*u+v]==(a!=b)
            for (u,v),(a,b,c) in zip(pairs,CUBE)) for k,table in result["wire"].items()}
    return result


if __name__ == "__main__":
    r = experiment()
    (HERE/"report.json").write_text(json.dumps(r,indent=2)+"\n")
    print(r["winner"],r["wire"],r["archive"])
    for g,d in r["groups"].items():
        print(g,"false alarms, detections, correct, left, right, both, double, ceiling, noise_flips, tokens, digit_top")
        for k,v in d["arms"].items():
            print(k,*list(v.values())[:11])
        print("control A B C diff zero tokens top")
        for k,v in d["controls"].items():
            print(k,*(v[i] for i in ("A","B","C","difference","zero","tokens","top")))


"""Substitute only the visible prior reply. The join retains the real one."""
from .surfaces import cases, ask
from .machine import records


def diagnosis(group, data):
    controls, arms = data["controls"], data["arms"]
    rows = list(cases(group))
    a,b,_ = group.split()
    u = list(map(int,controls["A"]["outputs"]))
    replies = [list(map(int,controls["force"+str(i)]["outputs"])) for i in range(2)]
    def read(mask):
        return [replies[u[6*((i//6)^mask)+i%6]][i]
                for i in range(len(rows))]
    actual = read(0)
    assert "".join(str(2*x+y) for x,y in zip(u,actual)) == arms["shared"]["messages"]
    truth = [bits[1] for bits,s in rows]
    donors = []
    for mask in range(1,8):
        v = read(mask)
        donors.append(dict(mask=mask,correct=sum(x==y for x,y in zip(v,truth)),
            gained=sum(x==y!=z for x,y,z in zip(v,truth,actual)),
            lost=sum(x==y!=z for x,y,z in zip(actual,truth,v)),
            verdict=sum((x!=y)==(bits[0]!=bits[1]) for x,y,(bits,s) in zip(u,v,rows))))
    def distance(x,y):
        return sum(i!=j for i,j in zip(x,y))
    def diff(x,y):
        return distance(controls[x]["outputs"],controls[y]["outputs"])
    witness = next((dict(scene=list(map(list,s)),first=u[i],second_if_0=replies[0][i],second_if_1=replies[1][i])
        for i,(bits,s) in enumerate(rows) if replies[0][i]!=replies[1][i]),None)
    return dict(donors=donors,reply_effect=diff("force0","force1"),witness=witness,
        order_effect=distance(arms["shared"]["outputs"],arms["sharedBA"]["outputs"]),
        repeat_effect=diff("repeat","A"),commute_fail=diff("direct","reverse"),
        assoc_fail=diff("left","right"),cancel_fail=diff("left","B"),
        length_match=all(records()[ask(s,a)]["length"]==records()[ask(s,"0")]["length"]
                         ==records()[ask(s,f"({a})")]["length"] for bits,s in rows))


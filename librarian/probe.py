"""One opportunity to test a suspected reversal. The environment alone assigns demand."""
from hashlib import sha256
import json

from .grow import HERE, save
from .value import Shelf, compile_policy, reward, territory
from .value_child import DIGEST, MIX
from .doubt import encounters


def child():
    raw = (HERE/"value_genes.json").read_bytes().replace(b"\r\n",b"\n")
    if sha256(raw).hexdigest()!=DIGEST:
        raise ValueError("unrecognized inherited chooser")
    return compile_policy(json.loads(raw)["11"])[0]


def original():
    cases = json.loads((HERE/"value_transfer.json").read_text())["tests"]
    return [Shelf(territory(*case["world"])) for case in cases]


def opportunity(s,choose,cue):
    assert choose(cue,0)==2
    side = choose(cue,1)
    records = []
    # Buy both first. Record which stored address actually runs before testing the rival.
    for action in (2,side):
        state = s.write(action)
        records.append([s.read(state,q) for q in range(4)])
    report = []
    for q in range(4):
        (pair,winners),(_,committed) = [r[q] for r in records]
        report.append(dict(q=q,second=pair[1],alternate=int(pair==s.routes[1]),
                           success=int(q in winners),forced=int(q in committed)))
    return report


def conditional(s,choose,cue,events):
    gains = {}
    for forced in (False,True):
        action = choose(cue,int(forced))
        scores = []
        for reverse in (False,True):
            misses = total = 0
            demand = MIX[3-cue if reverse else cue]
            for q,n in zip(s.roles,demand):
                hit = events[q]["forced" if forced else "success"]
                for prize in (5,15):
                    net = reward(hit,prize,action,0)
                    misses += n*(net<=0)
                    total += n*net
            scores.append([total/80,misses/80])
        if not forced:
            assert scores[0]==scores[1]
        gains["commit" if forced else "both"] = scores
    good,bad = [encounters(s,choose,r,False)[1]/640 for r in (False,True)]
    stable,changed = gains["commit"]
    cost = gains["both"][0][0]-(stable[0]+changed[0])/2
    rate = (changed[1]-stable[1])*(good-bad)/2
    return dict(gains=gains,opportunity_cost=cost,later_gain=rate,
                net={str(n):n*rate-cost for n in (1,9,10,15)})


def main():
    choose = child()
    reports = []
    for s in original():
        for cue in (1,3):
            events = opportunity(s,choose,cue)
            report = conditional(s,choose,cue,events)
            print(cue,s.roles,events,report)
            reports.append(dict(cue=cue,roles=s.roles,events=events,**report))
    save(HERE/"probe.json",reports)


if __name__=="__main__":
    main()

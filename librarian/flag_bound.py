"""One opportunity. Give rivals all truth tables, even access to the request role."""
from fractions import Fraction as F
from itertools import product
import json

from .grow import HERE, save
from .probe import original
from .value_child import MIX
from .witness import write
from .witness_child import inherited


def maximum(observations,stable,changed):
    keys = sorted(set(observations))
    best = -40
    answers = []
    for values in product((0,1),repeat=len(keys)):
        table = dict(zip(keys,values))
        diff = sum((b-a)*table[x] for x,a,b in zip(observations,stable,changed))
        if diff>best:
            best,answers = diff,[]
        if diff==best:
            answers.append(values)
    return dict(keys=keys,best=best,answers=answers)


def bounds(s):
    tag,_,_ = inherited()
    result = {}
    for cue in (1,3):
        plain,oriented = write(s,cue,0),write(s,cue,tag)
        old = [plain(q)[1:] for q in s.roles]
        new = [oriented(q)[1:] for q in s.roles]
        sensors = dict(role=list(range(4)),success=[x[1] for x in old],old=old,
                       flag=[x[0] for x in new],both=new)
        result[str(cue)] = {k:maximum(v,MIX[cue],MIX[3-cue]) for k,v in sensors.items()}
    return result


def main():
    a,b = map(bounds,original())
    assert a==b
    # Conditional on first eligibility j after the midpoint, 16-j later decisions.
    weights = [(F(3,4)**(j-1)/4,16-j) for j in range(1,17)]
    gain = F(25,16)
    baseline = F(451,2)
    values = {}
    for channel in a["1"]:
        separation = F(sum(row[channel]["best"] for row in a.values()),80)
        values[channel] = baseline+sum(p*n*separation*gain/2 for p,n in weights)
    values["sacrifice"] = values["both"]-sum(p*F(17,8) for p,_ in weights)
    assert values["role"]==values["both"]==values["flag"]
    assert values["success"]==baseline
    measured = json.loads((HERE/"check_inheritance.json").read_text())
    for arm,k in (("reward","success"),("backup","flag"),("tap","both"),("sacrifice","sacrifice")):
        assert abs(float(values[k])-measured[arm]["once"][2])<1e-8
    margin = (values["flag"]-values["old"])/sum(p for p,_ in weights)
    result = dict(bounds=a,means={k:float(v) for k,v in values.items()},
                  max_extra_cost_per_use=float(margin))
    print(result)
    save(HERE/"flag_bound.json",result)


if __name__=="__main__":
    main()

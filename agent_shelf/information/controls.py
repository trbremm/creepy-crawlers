"""Replay the causal controls and arithmetic comparisons from saved measurements."""
import json
import numpy as np
from single import HOME, CUBE, BASIS
from score import info, entropy
from transplant import LONG, SHORT, prompts


def patch():
    raw = json.loads((HOME/"patch1/raw.json").read_text())
    assert raw["layer"] == 12
    data = raw["rows"]
    for key,r in data.items():
        assert r["prompts"]==prompts(key[0],key[1:])
    def values(k,arm="base"):
        return np.array(data[k][arm]["logit"])
    out = {}
    for name in "XY":
        for u,v in [("0100","0010"),("1101","1011"),("10","00"),("11","01"),("01","00"),("11","10")]:
            delta = values(name+u)-values(name+v)
            out[name+u+"-"+v] = dict(mean=delta.mean(), positive=int(sum(delta>0)),
                                     deltas=delta.tolist())
    for arm in ["first","second","name","self"]:
        rows = []
        for s in SHORT:
            k = "X"+s
            donor = data[k][arm]["donor"]
            direction = 1 if arm in ("name","self") or s["first second".split().index(arm)]=="0" else -1
            base = values(k)
            delta = values(k,arm)-base
            rows.append(dict(history=k, donor=donor, signed=direction*delta.mean(),
                             abs=np.abs(delta).mean(), max_abs=np.abs(delta).max(),
                             unpatched=direction*(values(donor)-base).mean(),
                             mass=np.mean(data[k][arm]["mass"]),
                             hits=int(sum((values(k,arm)>0)==np.array(CUBE)[:,1]))))
        out[arm] = dict(rows=rows, **{k:np.mean([r[k] for r in rows])
                                     for k in ["signed","abs","unpatched","mass","hits"]})
    return out


def arithmetic(report):
    a,b,c = np.array(CUBE).T
    out = {}
    for name,r in report["pair"]["routes"].items():
        code = np.array(r["message"])
        x,y = code//2,code%2
        out[name] = {}
        for op,m in dict(pair=code,mean=(x+y)/2,difference=x-y,relation=x^y,
                         cut=np.zeros(8),flip=(x^1)^y).items():
            out[name][op] = dict(entropy=entropy(m), ab=info(m,2*a+b),
                                 xor=info(m,a^b), after_write_A0=info(m,b))
    # One vote per binary fact. Explicitly abstain on a tie.
    routes = report["pair"]["routes"]
    q,s = [np.array(routes[name]["message"]) for name in ("qwen","smol")]
    q,s = [np.stack((m//2,m%2),1) for m in (q,s)]
    truth = np.array(CUBE)[:,:2]
    return dict(operations=out, vote=dict(accepted=int(sum((q==s).ravel())),
                correct=int(((q==s)&(q==truth)).sum()),ties=int((q!=s).sum())))


def movement(report):
    rows = report["ladder"]
    out = {}
    for n in range(2,8):
        for v,w in ("01","10"):
            control = np.array(rows[v*n]["logit"])
            shifts = {}
            for pos,s in [("oldest",w+v*(n-1)),("newest",v*(n-1)+w)]:
                delta = (int(w)-int(v))*(np.array(rows[s]["logit"])-control)
                shifts[pos] = delta.mean()
            out[v*n] = shifts
    return out


def replay():
    report = json.loads((HOME/"report.json").read_text())
    return dict(patch=patch(), communication=arithmetic(report), ladder=movement(report))


if __name__ == "__main__":
    print(json.dumps(replay(),indent=2))

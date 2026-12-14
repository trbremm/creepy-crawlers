"""Resolution control. Use frozen fits and new designs only."""
import json
import numpy as np
from apprentice import HOME, kernel, simulate, save, targets


def probe(root):
    p=json.loads((root/"plan.json").read_text())
    w=np.load(root/"weights.npz")
    ports=p["language"]["ports"]
    a=np.random.default_rng(98101).uniform(.16,.84,(16,4))
    actual=targets(simulate(ports,a,"school"))[:,0]
    records=[]
    for fine in (False,True):
        offsets=np.vstack([s*np.eye(4) for s in (-1,1)])
        offsets=np.vstack([np.zeros((1,4))]+[offsets*i/100 for i in range(1,17)]) if fine else offsets*.16
        b=a[:,None,:]+offsets
        for seed in (11,29,47):
            x=w[f"x{seed}"]
            coef=w[f"coef{seed}"][:,0]
            mu=w[f"mu{seed}"][0]
            k=kernel(a,x)
            v=np.linalg.solve(kernel(x,x)+.04*np.eye(len(x)),k.T).T
            error=actual-(mu+k@coef)
            forecasts=[]
            for i,candidates in enumerate(b):
                t=kernel(candidates,x)
                prior=mu+t@coef
                gain=(kernel(candidates,a[i:i+1])[:,0]-t@v[i])/(1.04-k[i]@v[i])
                forecasts.append([prior,prior+gain*error[i-1],prior+gain*error[i]])
            picks=abs(np.array(forecasts)-223).argmin(2)
            chosen=b[np.arange(len(a))[:,None],picks]
            records.append(dict(seed=seed,fine=fine,picks=picks.tolist(),chosen=chosen.tolist()))
    # Selection is finished for all arms before any outcome is returned.
    print("start",abs(actual-223).mean())
    for r in records:
        ids=np.array(r["picks"])
        links=targets(simulate(ports,np.array(r["chosen"]).reshape(-1,4),"school"))[:,0].reshape(-1,3)
        r["links"]=links.tolist()
        loss=abs(links-223)
        delta=loss[:,:2]-loss[:,2:]
        print(r["seed"],r["fine"],"errors blind/shuffled/true",loss.mean(0),
              "same",(ids[:,:2]==ids[:,2:]).sum(0),"wins",(delta>0).sum(0),"loss",(delta<0).sum(0))
    return dict(starts=a.tolist(),original=actual.tolist(),records=records)


if __name__=="__main__":
    root=HOME/"apprentice1"
    result=probe(root)
    if (root/"resolution.json").exists():
        assert result==json.loads((root/"resolution.json").read_text())
    else:
        save(root,"resolution.json",result)

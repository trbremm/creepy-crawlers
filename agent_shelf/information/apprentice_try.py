"""Run a new four-clause request through frozen school 11."""
import argparse
import numpy as np
from apprentice import HOME, FIELDS, scribe, save, kernel, simulate


def trial(out,parts,goal):
    root=HOME/"apprentice1"
    if out.exists():
        raise FileExistsError("Choose a new directory for the two genomes")
    texts=[]
    for i in range(4):
        context=parts[:i]+parts[i+1:]
        texts.extend(scribe.prompt(context+[q]) for q in (parts[i],"Wait"))
    for left,right in (("Avoid the hunter","Approach the food"),("Approach the food","Avoid the hunter")):
        texts.extend(scribe.prompt([left,q]) for q in (right,"Wait"))
    states,_=scribe.encode(texts)
    diffs=states[::2].astype(float)-states[1::2]
    w=np.load(root/"weights.npz")
    ports=[]
    for z in diffs[4:]:
        scores=z@np.load(scribe.ROOT/"weights.npz")["matched1"]
        ports.append([int(scores[:2].argmax()),int(scores[2:].argmax())])
    start=.2+.6*((diffs[:4]*w["language"]).sum(1)>0)
    x=w["x11"]
    def predict(xs):
        return kernel(xs,x)@w["coef11"]+w["mu11"]
    prior=predict(start[None])[0]
    print("ports",ports,"unit settings",dict(zip(FIELDS,start.tolist())))
    print("predicted links and safe meals per episode",prior)
    observed=simulate(ports,[start],"school")[0]
    print("grew",observed)
    candidates=start+.16*np.vstack([np.eye(4),-np.eye(4)])
    k=kernel(x,start[None])[:,0]
    v=np.linalg.solve(kernel(x,x)+.04*np.eye(len(x)),k)
    gain=(kernel(candidates,start[None])[:,0]-kernel(candidates,x)@v)/(1.04-k@v)
    pre=predict(candidates)
    post=pre+gain[:,None]*(np.array([observed["links"],observed["food"]])-prior)
    def pick(y):
        return int(abs(y[:,0]-223).argmin() if goal=="links" else y[:,1].argmax())
    designs=[start,candidates[pick(pre)],candidates[pick(post)]]
    records=[]
    for label,z,g,test in zip(["initial","blind","feedback"],designs,
                               simulate(ports,designs,"freeze"),simulate(ports,designs,"test")):
        print(label,z,test)
        records.append(dict(id=label,g=g,test=test))
    out.mkdir()
    save(out,"children.json",records)
    save(out,"request.json",dict(parts=parts,goal=goal,prior=prior.tolist(),observed=observed,
         forecasts=pre.tolist(),updated=post.tolist()))


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("out",type=type(HOME))
    cli.add_argument("goal",choices=["links","food"])
    cli.add_argument("parts",nargs=4,help="In order: budding, copying, docking, firing")
    args=cli.parse_args()
    trial(args.out,args.parts,args.goal)

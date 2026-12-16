"""Paired interventions on frozen readers. No optimizer or target input to the volumes."""
import copy
import json
from pathlib import Path
import numpy as np
from .receiver_cases import develop, EXAM
from .tuning import modes, info, Tissue
from .strain_lab import reflected
from volumes.receiver import Receiver


def evaluate(cp,train,data):
    dna = cp["recipe"]
    source,board = develop(dna)
    m = Receiver(board,dna)
    head = cp["learned"]
    x,q,y,t = (data[k] for k in ("shape","probe","target","delay"))
    def score(z):
        good = (z>0)==(y>0)
        return dict(mean=float(good.mean()),times=[float(good[t==d].mean()) for d in EXAM],
                    bits=info(y,np.where(z>0,1,-1)))
    def run(shape=x, probe=q, **kw):
        return m.respond(shape,probe,head,**kw)
    out = {}
    z = run()
    out["learned"] = score(z)
    out["single"] = score((data["single"]-cp["single"]["center"])@cp["single"]["weights"])
    for k,h in enumerate(cp["fixed"]):
        out[f"fixed{k}"] = score(m.respond(x,q,h))
    out["clamp"] = score(run(clamp=True))
    out["disconnect"] = score(run(x*0))
    out["no_query"] = score(run(probe=q*0))
    out["wrong_address"] = score(run(x[:,::-1]))
    out["one_seam"] = score(run(mirrors=1))
    np.testing.assert_array_equal(run(mirrors=2),z)
    # Mirror the whole material including receptor axes and radial query forces.
    rev = Receiver(reflected(board),dna)
    h = copy.deepcopy(head)
    h["receptors"] = (np.array(h["receptors"])*[1,-1,1]).tolist()
    np.testing.assert_allclose(rev.respond(x,q,h,mirrors=1),z,atol=1e-10)
    path,_ = m.bend(x,q)
    out["linear_cells"] = score(m.read(path,head,linear=True)[0])
    out["saturated_cells"] = m.read(path,head)[1]
    out["displacement_max"] = float(np.max(np.linalg.norm(path,axis=-1)))
    out["predictions"] = np.sign(z).tolist()
    for mild,settings in dict(soft=dict(stiffness=.5),stiff=dict(stiffness=2.),
                              plastic=dict(plastic=1.),half_leak=dict(leak=.5),
                              leak=dict(leak=1.),limit=dict(saturation=.001),
                              strong_limit=dict(saturation=.0001),
                              both=dict(leak=.5,saturation=.001)).items():
        out[mild] = score(run(**settings))
    # Preserve sample energy while changing spatial mixing. Compare to
    # attenuation with the original directions held fixed.
    for name,v in (("leak",.5*x+.5*(m.mix@x)),("limit",.001*np.tanh(x/.001))):
        ratio = np.linalg.norm(v,axis=(1,2))/np.linalg.norm(x,axis=(1,2))
        out[name+"_matched"] = score(run(v/ratio[:,None,None]))
        out[name+"_gain"] = score(run(x*ratio[:,None,None]))
    _,r = m.bend(x,q,plastic=1.)
    out["after_write"] = score(run(rest=r))
    out["after_other"] = score(run(rest=np.roll(r,1,axis=0)))
    # Probe-only evidence of a persistent change after removing all drive.
    empty,_ = m.bend(x*0,q*0,rest=r)
    out["residual_rms"] = float(np.sqrt(np.mean(empty[-1]**2)))
    # Estimate modal sensitivity from training inputs only. Each cut measures
    # change in signed output relative to the energy removed.
    rates,V = modes(Tissue(source))
    xx,qq = train["shape"],train["probe"]
    base = run(xx,qq)
    effects = []
    def remove(a,v):
        flat = a.reshape(-1,48)
        return (flat-(flat@v)@v.T).reshape(a.shape)
    for v in V.T:
        cut = remove(xx,v[:,None])
        effects.append(float(np.linalg.norm(base-run(cut,qq))/np.linalg.norm(xx-cut)))
    order = np.argsort(effects)
    out["sensitivity"] = effects
    out["rates"] = rates.tolist()
    for name,ids in dict(top=order[-12:],bottom=order[:12],slow=np.arange(12),
                         fast=np.arange(36,48)).items():
        cut = remove(x,V[:,ids])
        out[name] = dict(**score(run(cut)),removed=float(np.sum((x-cut)**2)/np.sum(x**2)))
    out["random_cuts"] = [score(run(remove(x,V[:,ids])))["mean"]
                          for ids in (np.random.default_rng(s).permutation(48)[:12] for s in range(12))]
    return out


def exam(cases,folder,verify=False):
    for seed in range(1,4):
        cp = json.loads((folder/f"reader-{seed}.json").read_bytes())
        train,data = [np.load(cases/f"{k}-{seed}.npz") for k in ("train","exam")]
        out = evaluate(cp,train,data)
        path = folder/f"exam-{seed}.json"
        if verify:
            if json.loads(path.read_bytes()) != out:
                raise ValueError("Changed receiver outcome")
        else:
            with path.open("w") as f:
                json.dump(out,f,allow_nan=False)
        print(seed,out["learned"],{k:round(v["mean"],3) for k,v in out.items() if isinstance(v,dict)},
              flush=True)


if __name__=="__main__":
    import sys
    exam(Path(sys.argv[1]),Path(sys.argv[2]),"--verify" in sys.argv)

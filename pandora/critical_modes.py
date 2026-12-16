"""Check the frozen zero-strain tangent independently of the live JS integrator."""
import json
from pathlib import Path
import numpy as np
from .shadow import dna, save, digest


def audit(folder):
    folder=Path(folder)
    data=json.loads((folder/"evidence.json").read_bytes())
    board=dna.grow(dna.write())
    if data["anatomy"]!=digest(board):
        raise ValueError("Anatomy mismatch")
    n=len(board["bonds"])
    incidence=np.zeros((len(board["geometry"]["xyz"]),n))
    for k,(i,j,_) in enumerate(board["bonds"]):
        incidence[[i,j],k]=1
    exchange=1-np.exp(-.1*board["material"]["diffusion"])
    # Field ports without mechanical contacts contribute no exchange.
    incidence=incidence[incidence.any(axis=1)]
    mix=(1-exchange)*np.eye(n)+exchange*.5*incidence.T@(incidence/incidence.sum(1,keepdims=True))
    np.testing.assert_allclose(mix.sum(1),1)
    records=[]
    for row in data["rows"]:
        gain=row["gain"]
        z=np.array(row["z"])
        diag=gain/(1+5*z*z)
        # M D is similar to sqrt(D) M sqrt(D).
        spectrum=np.linalg.eigvalsh(np.sqrt(np.outer(diag,diag))*mix)
        x=np.ones(n)
        for _ in range(10):
            x=mix@(diag*x)
        ratio=np.linalg.norm(x)/np.sqrt(n)
        np.testing.assert_allclose(ratio,row["restAfter"],rtol=1e-8)
        records.append(dict(seed=row["seed"],gain=gain,radius=float(spectrum[-1]),
                            expanding=int(sum(spectrum>1)),uniform=float(diag.mean())))
    save(folder/"modes.json",records)
    for gain in sorted({r["gain"] for r in records}):
        rows=[r for r in records if r["gain"]==gain]
        print(round(gain,3),{k:round(float(np.mean([r[k] for r in rows])),5)
                            for k in ("radius","expanding","uniform")})


if __name__=="__main__":
    import sys
    audit(sys.argv[1])

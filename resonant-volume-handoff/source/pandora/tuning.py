"""Two histories and a question. Offline material school, no live body."""
import argparse
import copy
import itertools
import json
from pathlib import Path

import numpy as np
from mendel.material import grow, write
from volumes import field_board, genome
from volumes.material import Tissue, norm
from volumes.portable import FieldRunner
from .strain_lab import SITE

LABELS = ["old", "recent", "agreement"]
MODES = ("both", "rigid", "elastic", "rest", "fade", "slow", "fast", "shuffle")
GRID = [(0.08, 3.), (.16, 3.), (.08, 9.), (.16, 9.)]
SHARED = True


def relay():
    module = dict(inputs=dict(x="dip64"), nodes=dict(r=genome.node("shelf_relay","@x")),
                  outputs=dict(out=dict(type="dip64",source="r.out")))
    part = dict(kernel="shelf_relay",id="relay_avg_s3",density=1)
    return FieldRunner(field_board.compile_board(dict(version=1,entry="main",
                                                       modules=dict(main=module),part=part)))


def question(r, x):
    r.reset()
    for _ in range(2):
        value = r.step(dict(x=float(x)))["out"]
    return value


def modes(t):
    # Linearize the same overdamped spring law about the undeformed cloud.
    # Anchored ports have no independent coordinates.
    q = np.eye(len(t.c))[:,t.cells]
    edge = q[t.i]-q[t.j]
    unit = (t.origin[t.i]-t.origin[t.j])/t.original[:,None]
    jac = (edge[:,:,None]*unit[:,None,:]).reshape(len(edge),-1)
    return np.linalg.eigh(3*np.eye(jac.shape[1])+2*jac.T@jac)


def spectrum(t):
    rates,vec = modes(t)
    h = np.eye(len(t.c))[t.i]-np.eye(len(t.c))[t.j]
    lap = h.T@h/t.degree
    chem = np.linalg.eigvalsh(t.p["clearance"]*np.eye(len(t.c))+t.p["diffusion"]*lap)
    # Local neural Jacobian at the 100th quiet tick. Check stationarity.
    t.couple()
    for _ in range(100):
        t.step(dict(travel=[0,0],probe=[0,0]))
    y = np.array(next(iter(t.states.values())))[t.cells]
    t.step(dict(travel=[0,0],probe=[0,0]))
    next_y = np.array(next(iter(t.states.values())))[t.cells]
    target = y+(next_y-y)/t.alpha
    jac = (1-t.alpha)*np.eye(len(y))+t.alpha*(1-target*target)[:,None]*(
        t.matrix[:,t.cells]+np.diag(np.array(t.w["A"])[t.cells]))
    roots = np.linalg.eigvals(jac)
    # Drive a localized patch in the x direction, measure the same patch.
    f = np.exp(-norm(t.origin[t.cells]-SITE)**2/.25)
    f /= norm(f)
    power = (vec[::3].T@f)**2
    freq = np.geomspace(.04,12,32)
    z = (power/(rates+2j*np.pi*freq[:,None])).sum(1)
    return dict(mechanical=rates.tolist(),chemical=chem.tolist(),drift=float(norm(next_y-y)),
                neural=[[float(v.real),float(v.imag)] for v in roots],
                hz=freq.tolist(),gain=abs(z).tolist(),phase_deg=np.angle(z,deg=True).tolist(),
                susceptibility=np.stack((z.real,z.imag),1).tolist())


def present(t, xy):
    for _ in range(4):
        t.sample(xy,.1)


def observe(t, question_x):
    # Zero every neural register and hold material fixed during interrogation.
    t.reset()
    for _ in range(4):
        z, q = [0,0], [question_x,0]
        arrow = t.step(dict(travel=q if SHARED else z,probe=z if SHARED else q))["response"]
    return np.array(next(iter(t.states.values())))[t.cells].tolist()+arrow


def fading(t, x, y, gap, delay):
    # Presynaptic-only case of neurons/plastic.Rule. Give the comparison
    # access to the same drive, including an independently tuned time scale.
    basis = np.array(t.w["fa"])
    t.couple(True)
    rows = []
    for tau in (.25, 1., 5., 20.):
        trace = (.5*np.maximum(0,basis[:,0]*x)*np.exp(-(gap+.4+delay)/tau)
                 +.5*np.maximum(0,basis[:,1]*y)*np.exp(-delay/tau))
        rows.append([[(j,w*(1+np.tanh(trace[j]))) for j,w in line] for line in t.links])
    return rows


def block(board, rng, kinds, read_delay=None):
    amplitude, recent, probe = rng.uniform(.26,.39,3)
    gap, delay = rng.uniform(2.4,3.8), rng.uniform(.06,.19)
    if read_delay is not None:
        delay = read_delay
    t = Tissue(board)
    _,vec = modes(t)
    r = relay()
    questions = [question(r,sign*probe) for sign in (-1,1)]
    data = {k:[] for k in kinds}
    if "fade" in kinds:
        for i in range(1,4):
            data[f"fade{i}"] = []
    permutation = rng.permutation(len(t.cells))
    for a in (-1,1):
        parent = Tissue(board)
        present(parent,[float(a*amplitude),0])
        parent.relax(.12)
        plain = copy.deepcopy(parent)
        parent.pulse(SITE)
        parent.relax(gap-.12)
        if "elastic" in kinds:
            plain.relax(gap-.12)
        for b in (-1,1):
            t = copy.deepcopy(parent)
            present(t,[0,float(b*recent)])
            t.relax(delay)
            original = t.xyz.copy()
            for kind in kinds:
                if kind == "fade":
                    for i,links in enumerate(fading(t,a*amplitude,b*recent,gap,delay)):
                        t.links = links
                        data["fade" if not i else f"fade{i}"].extend(observe(t,q) for q in questions)
                    continue
                t.xyz[:] = original
                if kind == "elastic":
                    u = copy.deepcopy(plain)
                    present(u,[0,float(b*recent)])
                    u.relax(delay)
                    t.xyz[:] = u.xyz
                elif kind == "rest":
                    t.xyz[:] = parent.xyz
                elif kind in ("slow","fast","shuffle"):
                    d = original[t.cells]-t.origin[t.cells]
                    if kind == "shuffle":
                        change = d[permutation]
                    else:
                        v = vec[:,:24] if kind=="slow" else vec[:,24:]
                        change = (v@(v.T@d.ravel())).reshape(-1,3)
                    t.xyz[t.cells] = t.origin[t.cells]+change
                t.couple(kind=="rigid")
                data[kind].extend(observe(t,q) for q in questions)
    return data


def batch(board, seed, size, kinds):
    rng = np.random.default_rng(seed)
    blocks = [block(board,rng,kinds) for _ in range(size)]
    return {k:np.vstack([b[k] for b in blocks]) for k in blocks[0]}


def labels(n):
    return np.tile([[a,b,a*q] for a,b,q in itertools.product((-1,1),repeat=3)],(n//8,1))


def fit(x):
    center = x.mean(0)
    z = x-center
    weights = np.linalg.solve(z.T@z+1e-10*np.eye(x.shape[1]),z.T@labels(len(x)))
    return dict(center=center.tolist(),weights=weights.tolist())


def scores(head,x):
    return (x-head["center"])@head["weights"]


def rate(head,x):
    return ((scores(head,x)>0)==(labels(len(x))>0)).mean(0)


def info(y,p):
    # Plug-in information for a balanced binary target and binary decisions.
    h = np.histogram2d(y,np.where(np.asarray(p)>0,1,-1),bins=[[-2,0,2],[-2,0,2]])[0]/len(y)
    pp = h.sum(1)[:,None]*h.sum(0)
    keep = h>0
    return float((h[keep]*np.log2(h[keep]/pp[keep])).sum())


def report(head,x):
    z = scores(head,x)
    y = labels(len(x))
    right = (z>0)==(y>0)
    return dict(accuracy=right.mean(0).tolist(),joint=float(right.all(1).mean()),
                bits=[info(a,b) for a,b in zip(y.T,z.T)],
                decisions=np.where(z>0,1,-1).tolist())


def tune(seed):
    candidates = []
    for force,clearance in GRID:
        dna = write(seed,contraction=force,clearance=clearance)
        board = grow(dna)
        x = batch(board,17,5,["both"])["both"][:,:16]
        dev = batch(board,67,3,["both"])["both"][:,:16]
        acc = rate(fit(x),dev)
        candidates.append(dict(dna=dna,development=acc.tolist()))
    return max(candidates,key=lambda v:(min(v["development"]),sum(v["development"]))),candidates


def school(seed):
    best,grid = tune(seed)
    board = grow(best["dna"])
    train = batch(board,17,5,MODES)
    dev = batch(board,67,3,MODES)
    heads = {k:fit(x[:,:16]) for k,x in train.items()}
    comparator = max((k for k in heads if k.startswith("fade")),
                     key=lambda k:rate(heads[k],dev[k][:,:16]).mean())
    arrow = fit(train["both"][:,16:])
    test = batch(board,314159 if SHARED else 20261214,12,MODES)
    x = test["both"][:,:16]
    results = {k:report(heads[k],v[:,:16]) for k,v in test.items()}
    results["arrow"] = report(arrow,test["both"][:,16:])
    fixed = {k:report(heads["both"],v[:,:16]) for k,v in test.items()}
    noise = np.random.default_rng(42).standard_normal(x.shape)
    precision = {str(s):rate(heads["both"],x+s*noise).tolist() for s in (1e-7,1e-6,1e-5,1e-4,.001)}
    return dict(seed=seed,shared=SHARED,selected=best,grid=grid,heads=heads,arrow=arrow,baseline=comparator,
                exam=results,frozen=fixed,noise=precision,spectrum=spectrum(Tissue(board)),
                responses=test["both"].tolist())


def main():
    global SHARED
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--separate", action="store_true")
    parser.add_argument("--out",type=Path,required=True)
    args = parser.parse_args()
    SHARED = not args.separate
    args.out.mkdir(parents=True,exist_ok=False)
    for seed in range(1,4):
        data = school(seed)
        (args.out/f"seed-{seed}.json").write_text(json.dumps(data,allow_nan=False),encoding="utf8")
        print(seed,data["selected"],{k:v["accuracy"] for k,v in data["exam"].items()},flush=True)


if __name__ == "__main__":
    main()

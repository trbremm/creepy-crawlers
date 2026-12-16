"""Activity-loaded hinges on the existing hyperbolic receiver geometry."""
from pathlib import Path
import json
import numpy as np
import torch
from geom import hyp_dist
from router_school import Router, layout
from moire_router import fields, tick

HERE=Path(__file__).resolve().parent
DEPTH=7
N=2**DEPTH
WAVES=fields(DEPTH,"pair")


class Hinges:
    def __init__(self,n,plastic=True):
        self.angle=np.zeros(n)
        self.rest=np.zeros(n)
        self.plastic=plastic

    def step(self,activity,load):
        torque=activity[::2]-activity[1::2]
        self.angle+=.45*(self.rest+load*torque-self.angle)
        strain=self.angle-self.rest
        if self.plastic:
            excess=np.sign(strain)*np.maximum(0,np.abs(strain)-.02)
            self.rest=np.clip(self.rest+.055*excess,-.24,.24)

    def settle(self):
        for _ in range(60):
            self.step(np.zeros(2*len(self.rest)),0)
        np.testing.assert_allclose(self.angle,self.rest,atol=1e-12)


def geometry(model,placement,angle):
    z,d=layout(DEPTH,"hyp",2,placement,.5,False,25,bend=angle)
    np.testing.assert_allclose(hyp_dist(z[1:],np.repeat(z[:N-1],2)),1,atol=1e-9)
    return z,model.links(d,2)


def send(model,links,waves):
    state=torch.zeros(len(waves),2*N-1)
    for _ in range(DEPTH+1):
        state=tick(model,state,waves,links)
    return state


def exposure(model,placement,h,load,address,count):
    history=[]
    for _ in range(count):
        _,links=geometry(model,placement,h.angle)
        state=send(model,links,WAVES[address:address+1])[0]
        h.step(state[1:].numpy(),load)
        history.append([float(h.angle[0]),float(h.rest[0]),float(state[N-1+address])])
    return history


def assess(model,placement,h,reference):
    _,links=geometry(model,placement,h.angle)
    out=send(model,links,WAVES)[:,-N:]
    bits=out>.5
    missing=(~bits.diag()).nonzero().flatten().tolist()
    extra=(bits & ~torch.eye(N,dtype=torch.bool)).nonzero().tolist()
    return dict(correct=int((bits==torch.eye(N,dtype=torch.bool)).all(1).sum()),
                missing=missing,extra=extra,delta=float((out-reference).abs().max()),
                bend=float(np.max(abs(h.angle))),root=float(h.angle[0]))


@torch.no_grad()
def run():
    torch.set_num_threads(1)
    weights=json.loads((HERE/'results/router_mixed_reach_20261211.json').read_text())['weights']
    out=[]
    for seed in (1,2,3):
        model=Router()
        model.load_state_dict({k:torch.tensor(v) for k,v in weights[f'hyp:{seed}'].items()})
        model.radius.fill_(.8)
        placement=5200+seed
        z,links=geometry(model,placement,None)
        straight=Hinges(N-1)
        z0,l0=geometry(model,placement,straight.angle)
        assert np.array_equal(z,z0) and torch.equal(links,l0)
        ref=send(model,links,WAVES)[:,-N:]
        baseline=assess(model,placement,straight,ref)
        for load in (.04,.09,.16):
            for plastic in (False,True):
                h=Hinges(N-1,plastic)
                history=exposure(model,placement,h,load,0,24)
                loaded=assess(model,placement,h,ref)
                h.settle()
                cooled=assess(model,placement,h,ref)
                rest=h.rest.tolist()
                clone=Hinges(N-1,plastic)
                clone.angle[:]=clone.rest[:]=json.loads(json.dumps(rest))
                rebuilt=assess(model,placement,clone,ref)
                assert rebuilt["missing"]==cooled["missing"] and rebuilt["extra"]==cooled["extra"]
                assert abs(rebuilt["delta"]-cooled["delta"])<1e-6
                if not plastic: assert cooled==baseline or cooled['delta']<1e-6
                reverse=exposure(model,placement,h,load,N-1,24)
                h.settle()
                after=assess(model,placement,h,ref)
                row=dict(seed=seed,placement=placement,load=load,plastic=plastic,baseline=baseline,
                         history=history,loaded=loaded,rest=rest,cooled=cooled,rebuilt=rebuilt,
                         reverse=reverse,after=after)
                out.append(row)
                print(seed,load,plastic,*[r["correct"] for r in (baseline,loaded,cooled,after)],
                      round(cooled['root'],4),round(after['root'],4),round(cooled['delta'],5),flush=True)
    return out


if __name__=="__main__":
    with (HERE/"results/plastic_tree_20261216.json").open("x") as f:
        json.dump(run(),f,allow_nan=False)

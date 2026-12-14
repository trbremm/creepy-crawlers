"""Bound the fear response by the remaining distance to the actuator limit."""
import hashlib
import json
from pathlib import Path
import sys
import numpy as np
import torch
from gate_transplant import OUT, WEIGHTS, CH, Gate, load, run
from fear_cross import Trial

ROOT = OUT/"headroom"
WORLDS = list(range(63100,63164))
ARMS = ["plain","additive","scaled","spatial"]


def transfer(actual,source,target):
    delta = actual-source
    up = delta>=0
    span = np.where(up,1-source,source)
    use = np.divide(delta,span,out=np.zeros_like(delta),where=span>0)
    return target + use*np.where(up,1-target,target)


class Reader:
    def __init__(self,width,nets):
        self.gates = {k:Gate(k,net,2*width) for k,net in nets.items()}
        self.raw = np.zeros(width)

    def inputs(self,fields):
        zero = fields.copy()
        zero[:,1,0] = 0
        both = np.concatenate((fields,zero))
        reads = {k:np.split(g.step(both),2) for k,g in self.gates.items()}
        (p,p0),(s,s0) = reads["plain"],reads["spatial"]
        for actual,base in ((p,p0),(s,s0)):
            rebuilt = transfer(actual[:,0],base[:,0],base[:,0])
            assert np.max(abs(rebuilt-actual[:,0]))<1e-12
        return p[:,0],p0[:,0],s[:,0],s0[:,0],p[:,1]

    def step(self,fields):
        a,b,c,d,rest = self.inputs(fields)
        scaled = transfer(a,b,d)
        assert np.all((scaled>=0)&(scaled<=1))
        self.raw = np.concatenate([np.split(y,4)[i] for i,y in enumerate((a,d+(a-b),scaled,c))])
        return np.column_stack((self.raw.clip(0,1),rest))


class Control(Trial):
    def reset(self,width):
        super().reset(width)
        self.sel = [Reader(width,self.nets)]


@torch.inference_mode()
def verify():
    x = np.random.default_rng(128).random((512,2,2))
    x[:,1,0] *= 1.5
    x[:,1,1] = x[:,1,1]>.5
    x[:64,1,0] = 0
    f = np.tile(x,(4,1,1))
    nets = load()
    reader = Reader(len(f),nets)
    reader.step(f)
    result = reader.step(f).reshape(4,len(x),2)
    for name,i in [("plain",0),("spatial",3)]:
        gate = Gate(name,nets[name],len(f))
        gate.step(f)
        native = gate.step(f).reshape(4,len(x),2)
        np.testing.assert_array_equal(result[i,:,0],native[i,:,0])
        if i==0:
            np.testing.assert_array_equal(result[:,:,1],native[:,:,1])
    np.testing.assert_array_equal(result[2,:64,0],result[3,:64,0])
    print("Endpoints and zero fear verified",flush=True)


if __name__=="__main__":
    verify()
    folder = Path(sys.argv[1]) if len(sys.argv)>1 else ROOT
    folder.mkdir(parents=True,exist_ok=False)
    data = dict(worlds=WORLDS,arms=ARMS,sha256=hashlib.sha256(WEIGHTS.read_bytes()).hexdigest(),boards={})
    for body in (1,2):
        data["boards"][body] = run(body,WORLDS,folder,Control)
        (folder/"scores.json").write_text(json.dumps(data,indent=1))

"""Freeze the rest gate. Cross zero-fear output and the fear-dependent change."""
from pathlib import Path
import sys
import hashlib
import json
import numpy as np
import torch
from gate_transplant import ARMS, Body, WEIGHTS, OUT, run, load, Gate, CH

WORLDS = list(range(58100,58228))
DEST = OUT/"fear_cross"


class Split:
    def __init__(self,width,nets):
        self.gates = {k:Gate(k,net,2*width) for k,net in nets.items()}
        self.raw = np.zeros(width)
        self.width = width//4
        assert width == self.width*4

    def step(self,fields):
        zero = fields.copy()
        zero[:,1,0] = 0
        both = np.concatenate((fields,zero))
        reads = {k:np.split(g.step(both),2) for k,g in self.gates.items()}
        out = reads["plain"][0].copy()
        for i,(base,response) in enumerate(ARMS.values()):
            rows = slice(i*self.width,(i+1)*self.width)
            actual, null = reads[response]
            delta = actual[rows,0]-null[rows,0]
            raw = reads[base][1][rows,0]+delta
            if base==response:
                assert np.max(abs(raw-actual[rows,0])) < 1e-12
                raw = actual[rows,0]
            self.raw[rows] = raw
        out[:,0] = self.raw.clip(0,1)
        assert np.array_equal(out[:,1],reads["plain"][0][:,1])
        return out


class Trial(Body):
    def reset(self,width):
        CH.Brain.reset(self,width)
        self.sel = [Split(width,self.nets)]
        assert self.drives is None and self.fplast is None and isinstance(self.latch,CH.Latch)
        self.ticks = 0
        self.stats = np.zeros((4,width),dtype=np.int64)

    def step(self,obs):
        # The consumer uses the preceding proposal, before the next field update.
        raw = self.sel[0].raw
        assert np.array_equal(self.g[:,0],raw.clip(0,1))
        alive = obs["alive"]
        self.stats += np.stack((alive,alive & (raw<0),alive & (raw>1),
                                alive & (raw>.5)))
        return super().step(obs)

    def save_diagnostics(self,folder,body):
        np.savez_compressed(folder/f"limits{body}.npz",counts=self.stats.reshape(4,4,-1),
                            fields=["live_ticks","below_zero","above_one","above_half"])


@torch.inference_mode()
def verify():
    nets = load()
    x = np.random.default_rng(59100).random((256,2,2))
    x[:,1,1] = x[:,1,1]>.5
    x[:,1,0] *= 1.5
    x[:32,1,0] = 0
    cross = Split(1024,nets)
    repeated = np.tile(x,(4,1,1))
    cross.step(repeated)
    y = cross.step(repeated).reshape(4,len(x),2)
    a,b,c,d = cross.raw.reshape(4,len(x))
    np.testing.assert_allclose(a+d,b+c,atol=1e-12)
    np.testing.assert_array_equal(a[:32],c[:32])
    np.testing.assert_array_equal(b[:32],d[:32])
    for name,i in [("plain",0),("spatial",3)]:
        native = Gate(name,nets[name],1024)
        native.step(repeated)
        expected = native.step(repeated).reshape(4,len(x),2)
        np.testing.assert_array_equal(y[i,:,0],expected[i,:,0])
        if i==0:
            np.testing.assert_array_equal(y[:,:,1],expected[:,:,1])
    print("Verified endpoints, zero-fear identities and raw contrasts",flush=True)


if __name__=="__main__":
    verify()
    folder = Path(sys.argv[1]) if len(sys.argv)>1 else DEST
    folder.mkdir(parents=True,exist_ok=False)
    data = dict(worlds=WORLDS,arms=ARMS,roles=["baseline","response"],rest="plain",
                sha256=hashlib.sha256(WEIGHTS.read_bytes()).hexdigest(),boards={})
    for body in (1,2):
        data["boards"][body] = run(body,WORLDS,folder,Trial)
        (folder/"scores.json").write_text(json.dumps(data,indent=1))

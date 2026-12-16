"""Frozen output transplant. Each of four bodies gets its own sensory feedback."""
import hashlib
import json
from pathlib import Path
import sys
from unittest.mock import patch
import numpy as np
import torch
from attention_eval import Gate
from attention_gates import CH, WD, OUT, make

WORLDS = list(range(53100,53228))
ARMS = {"A":("plain","plain"), "B":("spatial","plain"),
        "C":("plain","spatial"), "D":("spatial","spatial")}
WEIGHTS = OUT/"seed29.pt"
DEST = OUT/"transplant"


def load():
    state = torch.load(WEIGHTS,map_location="cpu",weights_only=True)
    nets = {}
    for name,k in (("plain","attention"),("spatial","spatial")):
        net = make(k,29)
        net.load_state_dict(state[k])
        nets[name] = net.eval().requires_grad_(False)
    return nets


class Cross:
    def __init__(self,width,nets):
        self.gates = {k:Gate(k,net,width) for k,net in nets.items()}
        self.width = width//4
        assert width == self.width*4

    def step(self,fields):
        proposals = {k:g.step(fields) for k,g in self.gates.items()}
        result = np.empty_like(proposals["plain"])
        for i,(flee,rest) in enumerate(ARMS.values()):
            rows = slice(i*self.width,(i+1)*self.width)
            result[rows,0] = proposals[flee][rows,0]
            result[rows,1] = proposals[rest][rows,1]
        return result


class Body(CH.Brain):
    def __init__(self,body,nets):
        super().__init__("transplant",body)
        self.nets = nets

    def reset(self,width):
        super().reset(width)
        self.sel = [Cross(width,self.nets)]
        assert self.drives is None and self.fplast is None and isinstance(self.latch,CH.Latch)
        self.ticks = 0

    def step(self,obs):
        prev = self.g.copy()
        food = self.vf + [CH.EXPLORE,0.]
        escape = -self.vd
        arrow,speed = super().step(obs)
        assert np.array_equal(prev, np.column_stack((self.last["gf"],self.last["gr"])))
        assert np.array_equal(arrow,food+prev[:,:1].clip(0,1)*(escape-food))
        assert np.array_equal(speed,1-prev[:,1].clip(0,1))
        self.ticks += 1
        return arrow,speed


@torch.inference_mode()
def run(body,worlds,folder,board_type=Body):
    assert not WD.HILLS and WD.SECS == 120 and WD.DT == .1
    m = WD.Meadow(worlds*4)
    for values in (m.p,m.food,m.sp,m.th,m.sth):
        assert all(np.array_equal(a,values[:len(worlds)]) for a in np.split(values,4))
    b = board_type(body,load())
    b.reset(m.W)
    trace = []
    with patch.object(CH,"teacher",side_effect=AssertionError("teacher used")):
        for tick in range(1200):
            obs = m.obs()
            fear = b.fear.copy()
            arrow,speed = b.step(obs)
            if tick%10 == 0:
                trace.append(np.stack([m.alive,m.eaten,obs["hunger"],obs["fatigue"],fear,
                                       b.last["gf"],b.last["gr"],obs["spider_d"]],-1))
            m.step(arrow,speed)
    assert all(g.calls==b.ticks==1200 for g in b.sel[0].gates.values())
    if hasattr(b,"save_diagnostics"):
        b.save_diagnostics(folder,body)
    np.savez_compressed(folder/f"body{body}.npz",
         trace=np.array(trace,dtype="float32").reshape(120,4,len(worlds),8),
         fields=["alive","food","hunger","fatigue","fear","flee","rest","spider_distance"])
    result = {k:a.reshape(4,-1) for k,a in m.score().items()}
    print(body,{k:a.sum(1).tolist() for k,a in result.items() if k in ("points","eaten","caught","starved")},flush=True)
    return {k:a.tolist() for k,a in result.items()}


if __name__=="__main__":
    folder = Path(sys.argv[1]) if len(sys.argv)>1 else DEST
    folder.mkdir(parents=True,exist_ok=False)
    data = dict(worlds=WORLDS,arms=ARMS,sha256=hashlib.sha256(WEIGHTS.read_bytes()).hexdigest(),boards={})
    for body in (1,2):
        data["boards"][body] = run(body,WORLDS,folder)
        (folder/"scores.json").write_text(json.dumps(data,indent=1))

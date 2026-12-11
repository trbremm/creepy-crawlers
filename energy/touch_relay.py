"""Replace the old touch patch's reserve with a frozen shelf counter; replay its bend command."""
import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
import torch

from bend_budget import bend, budget

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "library"))
import twoway


def histories():
    burst = [0., 1.] * 40
    return {"quiet": [0.]*8, "burst": burst, **{f"wait{n}": burst+[0.]*n for n in (4,16,48)},
            "light": [0.,.2]*4, "heavy": [0.,.8]*4,
            "irregular": [.31,0.,.11,.69,0.,0.,.37,.91,0.,.13]}


@torch.no_grad()
def trial(seed, examples=None, calibrated_readout=None, slice_readout=None):
    examples = histories() if examples is None else examples
    arms = ["scaffold", "discrete", "relay", "bypass"]
    if calibrated_readout is not None:
        arms.append("calibrated")
    if slice_readout is not None:
        arms.append("slices")
    batch = len(examples)
    tape = twoway.Tape(twoway.lib.load(f"twoway_s{seed}"),10,1,seed,batch)
    def shift(direction, mask):
        state, arrows = tape.h, tape.ar
        tape.step(torch.full((batch,),direction), torch.full((batch,),twoway.FULL if direction else -twoway.FULL))
        tape.h = torch.where(mask[:,None],tape.h,state)
        tape.ar = torch.where(mask[:,None,None],tape.ar,arrows)
    def reading():
        return tape.ar[:,1:-1,0].mean(1)
    all_rows = torch.ones(batch,dtype=torch.bool)
    for direction in (False,True):
        for _ in range(14):
            shift(direction,all_rows)
        if not direction:
            empty = reading().clone()
    full = reading().clone()
    assert torch.all(full>empty)
    def reserve():
        return (2*(reading()-empty)/(full-empty)).clamp(0,2)
    lengths = torch.tensor([len(h) for h in examples.values()])
    continuous = torch.full((batch,),2.)
    slots = torch.full((batch,),10)
    paid = torch.zeros(batch,len(arms))
    for tick in range(1,int(lengths.max())+2):
        live = tick <= lengths+1
        probe = tick == lengths+1
        demand = torch.tensor([h[tick-1] if tick<=len(h) else 1. if tick==len(h)+1 else 0.
                               for h in examples.values()])
        if tick%4 == 0:
            slots = (slots+live.long()).clamp(max=10)
            shift(True,live)
        available = (continuous + .05*live).clamp(max=2)
        outputs = torch.stack([torch.minimum(available,demand),torch.minimum(slots*.2,demand),
                               torch.minimum(reserve(),demand),demand],dim=1)
        if calibrated_readout is not None:
            grant = torch.minimum(calibrated_readout(reading()), demand)
            outputs = torch.cat((outputs, grant[:, None]), dim=1)
        if slice_readout is not None:
            grant = torch.minimum(slice_readout(tape.ar[:,1:-1,0]), demand)
            outputs = torch.cat((outputs, grant[:, None]), dim=1)
        paid[probe] = outputs[probe]
        continuous = available-outputs[:,0]
        steps = (demand/.2+.5).floor().long()
        slots = (slots-steps).clamp_min(0)
        for j in range(int(steps.max())):
            shift(False,steps>j)

    skin = budget.drum.load(seed)
    n = len(budget.drum.K.cells(budget.SPACING)[0])
    pressure = torch.zeros(1,n,8)
    pressure[0,[24,48],:4] = math.log1p(5)
    q,sd = skin.qs(pressure)
    sources = q.repeat(batch*len(arms)+1,1)
    sources[:-1,24] *= paid.flatten()
    sources[-1] = 0
    fields = skin.field(sources,sd,budget.SPACING)
    segment = budget.drum.K.to_segments(fields.numpy(),budget.SPACING,16)
    port = torch.from_numpy(bend.ring_of(segment))
    net = bend.Net()
    net.load_state_dict(torch.load(Path(bend.HERE)/"runs"/f"tfield_bend_{seed}_es_2_best.pt",weights_only=True))
    up = down = torch.zeros(len(port),16,bend.M)
    own = torch.zeros(len(port),16,6)
    size = torch.full_like(own[...,:1],budget.drum.tt.LENGTH/16/.2)
    for t in range(20):
        a,up,down = net.step(own,torch.zeros_like(port) if t<8 else port,size,up,down)
    cmd = a[:,[6,12],0]-a[:,[6,12],1]
    cmd = (cmd[:-1]-cmd[-1]).reshape(batch,len(arms),2)
    rows = []
    for i,name in enumerate(examples):
        for j,arm in enumerate(arms):
            source_error = abs(float(paid[i,j]-paid[i,0]))
            motor_error = float((cmd[i,j]-cmd[i,0]).abs().max())
            rows.append(dict(seed=seed,history=name,arm=arm,source=float(paid[i,j]),command=cmd[i,j].tolist(),
                             source_error=source_error,motor_error=motor_error,
                             passed=source_error<=.1000001 and motor_error<=.0500001))
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    args = parser.parse_args()
    torch.set_num_threads(1)
    rows = [r for seed in (1,2,3) for r in trial(seed)]
    with args.output.open("x",encoding="utf-8") as file:
        json.dump(rows,file,indent=1,allow_nan=False)

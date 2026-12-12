"""Clamp one half of the frozen sensory port and sweep the other across matched bend receivers."""
import argparse
import json
from pathlib import Path

import numpy as np
import torch

from bend_budget import bend, budget, response_fields

LEVELS = np.arange(25) / 8


@torch.no_grad()
def curves(skin):
    cases, fields = response_fields(skin)
    segments = (np.arange(16) + .5) * budget.drum.tt.LENGTH / 16
    centers = budget.drum.K.cells(budget.SPACING)[0]
    batches, labels = [], []
    for i, case in enumerate(cases):
        if case["arm"] != "fresh" or case["wait"] or not case["paired"]:
            continue
        old = case["old"]
        new = 48 if old == 24 else 24
        varied = abs(segments-centers[new]) < abs(segments-centers[old])
        assert varied[case["sites"][1]] and not varied[case["sites"][0]]
        assert cases[i+2]["arm"] == "local"
        for clamp, fixed in (("fresh", fields[i]), ("conditioned",fields[i+2]), ("zero",np.zeros_like(fields[i]))):
            batch = np.repeat(fixed[None], len(LEVELS), axis=0)
            batch[:,varied] = LEVELS[:,None,None] * fields[i,varied]
            assert np.all(batch[:,~varied] == fixed[~varied])
            if clamp == "fresh":
                assert np.array_equal(batch[8], fields[i])
            batches.append(batch)
            labels.append(dict(skin=skin,old=old,side=case["side"],sites=case["sites"],clamp=clamp))
    inputs = np.concatenate(batches)
    port = torch.from_numpy(bend.ring_of(inputs))
    own = torch.zeros(len(inputs),16,6)
    lengths = torch.full_like(own[..., :1],budget.drum.tt.LENGTH/16/.2)
    rows = []
    for seed in (1,2,3):
        net = bend.Net()
        net.load_state_dict(torch.load(Path(bend.HERE)/"runs"/f"tfield_bend_{seed}_es_2_best.pt",weights_only=True))
        up = down = torch.zeros(len(inputs),16,bend.M)
        history = []
        for tick in range(20):
            a,up,down = net.step(own,torch.zeros_like(port) if tick<8 else port,lengths,up,down)
            if tick>=8:
                history.append((a[...,0]-a[...,1]).numpy())
        traces = np.stack(history,axis=-1).reshape(len(labels),len(LEVELS),16,12)
        blanks = {(label["old"],label["side"]): block[0] for label,block in zip(labels,traces) if label["clamp"]=="zero"}
        for label,block,batch in zip(labels,traces,batches):
            old,new = label["sites"]
            blank = blanks[label["old"],label["side"]]
            response = abs(block[:,new,-1]-blank[new,-1])
            onset = next((float(x) for k,x in enumerate(LEVELS) if x<=2.5 and np.ptp(response[k:])<=.05),None)
            rows.append(dict(**label,bend=seed,plateau=onset,response=response.tolist(),
                             field=batch[:,[old,new],0].tolist(),command=block[:,[old,new],:].tolist()))
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    args = parser.parse_args()
    torch.set_num_threads(1)
    rows = [r for seed in (1,2,3) for r in curves(seed)]
    with args.output.open("x",encoding="utf-8") as file:
        json.dump(dict(levels=LEVELS.tolist(),curves=rows),file,separators=(",",":"),allow_nan=False)

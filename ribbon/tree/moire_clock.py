"""Drive the frozen router with a continuous phase drift, one sample per tick."""
import argparse
import json
import numpy as np
import torch
from moire_router import HERE, Router, layout, sense, tick


@torch.no_grad()
def run():
    torch.set_num_threads(1)
    weights = json.loads((HERE/"results/router_mixed_reach_20261211.json").read_text())["weights"]["hyp:1"]
    model = Router()
    model.load_state_dict({k: torch.tensor(v) for k,v in weights.items()})
    model.radius.fill_(.8)
    _, distances = layout(7, "hyp", 2, 5201, .5, False, 25)
    links = model.links(distances, 2)
    data = dict(weights=weights, edges=[[i, j, links[i,j].item()]
                 for i,j in torch.nonzero(links).tolist()], runs={})
    for speed in [1, 0, -1]:
        h = torch.zeros(1,255)
        h[0,0] = 1
        # Each row of the tree receives the previous row's squared waves.
        a = np.zeros(7, complex)
        b = a.copy()
        outputs = []
        for t in range(134):
            angle = 2*np.pi*(t+.5)/128
            a[0], b[0] = np.exp(16j*angle), np.exp(1j*(16*angle + 2*np.pi*(speed*t+.5)/128))
            gates = np.repeat(sense(a,b,"pair"), 2**np.arange(7), axis=0)
            h = tick(model,h,torch.tensor(gates[None], dtype=torch.float32),links)
            a[1:], b[1:] = a[:-1]**2, b[:-1]**2
            outputs.append(torch.where(h[0,-128:]>.5)[0].tolist())
        data["runs"][str(speed)] = outputs
        print(speed, "correct", sum(v == [(speed*t)%128] for t,v in enumerate(outputs[6:])),
              "unique", len({i for v in outputs[6:] for i in v}), "early", outputs[:6])
    return data


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out")
    args = parser.parse_args()
    with open(args.out, "x", encoding="utf-8") as file:
        file.write("const clockData = " + json.dumps(run(), separators=(",",":")) + ";\n")

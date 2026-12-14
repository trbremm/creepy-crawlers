"""Compare the binary role switch only, with the same lane order."""
import json
from itertools import product
import numpy as np
import torch
from agent_shelf.information.branch_geometry import links
from transformer_shelf.radial import radial, PARTS
from transformer_shelf.scalar import ScalarBlock


def compare():
    torch.set_num_threads(1)
    cube = torch.tensor(list(product((0,1), repeat=3)))
    truth = torch.tensor([b if flag else a for flag,a,b in cube])
    attention = ScalarBlock("select")(cube[:,[0,2,1]].double())
    assert torch.equal(attention, truth)
    report = {}
    basis = torch.tensor(links(np.random.default_rng(106), 1))
    for seed in (11,29,47):
        p = torch.load(PARTS/f"hive_branch_s{seed}.pt", weights_only=True, map_location="cpu")
        h = torch.tanh((2*cube.double()-1) @ (basis @ p["curves"].double()) + p["bias"])
        scores = h.mean(0) @ p["read"].double()
        compiled = radial("branch", seed).bits(cube)
        report[seed] = dict(volume=int(((scores>0)==truth).sum()),
                            attention=int((compiled==truth).sum()), min_abs=float(scores.abs().min()))
    return dict(cases=len(truth), direct_attention=8, frozen=report)


if __name__ == "__main__":
    print(json.dumps(compare(), indent=2))

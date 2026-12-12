"""Root phase pair -> local interference -> frozen gate. Run from repository root."""
import argparse
import json
from pathlib import Path

import numpy as np
import torch

from router_school import Router, COPIES, layout, score

HERE = Path(__file__).resolve().parent
ALPHA = .7
# Local angular carriers at the two nominal socket axes in geom.frames order.
ANGLE = np.array([ALPHA, -ALPHA])
U = np.exp(1j * 32 * ANGLE)
V = np.exp(1j * (32 - np.pi/(2*ALPHA)) * ANGLE)


def launch(address, n, common=0., offset=0.):
    x = 2*np.pi*(address+.5)/n
    return np.exp(1j*(16*x+common)), np.exp(1j*(17*x+common+offset))


def sense(a, b, mode):
    left = a[..., None]*U
    right = b[..., None]*V
    if mode == "one":
        power = np.abs(left)**2/4
    elif mode == "other":
        power = np.abs(right)**2/4
    else:
        power = np.abs(left+right)**2/4
    return power if mode == "analog" else (power > .5).astype(float)


def fields(depth, mode, common=0., offset=0.):
    # Siblings inherit identical phases. Vectorize them by level in steady state.
    n = 2**depth
    ids = np.arange(n)
    a, b = launch(ids, n, common, offset)
    if mode == "reference":
        a = np.ones(n, dtype=complex)
        b = np.exp(2j*np.pi*(ids+.5)/n)
    levels = []
    for level in range(depth):
        levels.append(np.repeat(sense(a, b, mode)[:, None], 2**level, axis=1))
        if mode != "hold":
            a, b = a*a, b*b
    return torch.tensor(np.concatenate(levels, axis=1), dtype=torch.float32)


def tick(model, state, excitation, links):
    # Same gate as Router.logits. Only its socket match input is replaced.
    active = state[:, :excitation.shape[1], None]
    gate = torch.sigmoid(model.gate[0] + model.gate[1]*active + model.gate[2]*excitation)
    read = model.read_bias + model.read_gain * (gate.flatten(1) @ links)
    return torch.cat((torch.ones_like(state[:, :1]), read.sigmoid()), dim=1)


def paired(model, links, depth, excitation):
    n = 2**depth
    state = torch.zeros(n, 2*n-1)
    for _ in range(depth+1):
        state = tick(model, state, excitation, links)
    wanted = torch.eye(n, dtype=torch.bool)
    old = torch.arange(n).repeat_interleave(4)
    new = old ^ torch.tensor([1, 3, n//2, n-1]).repeat(n)
    moved = state[old]
    # New phase reaches one more layer per tick. Unreached forks still see the old wave.
    old_field, new_field = excitation[old], excitation[new]
    for t in range(depth):
        boundary = 2**(t+1)-1
        moved = tick(model, moved, torch.cat((new_field[:, :boundary],
                                            old_field[:, boundary:]), dim=1), links)
    return dict(fresh=int(((state[:, -n:] > .5) == wanted).all(1).sum()),
                changed=int(((moved[:, -n:] > .5) == wanted[new]).all(1).sum()))


@torch.no_grad()
def run():
    torch.set_num_threads(1)
    weights = json.loads((HERE/"results/router_mixed_reach_20261211.json").read_text())["weights"]
    depth, n = 7, 128
    common = np.random.default_rng(42).uniform(-np.pi, np.pi, n)
    waves = dict(pair=fields(depth, "pair", common), reference=fields(depth, "reference"),
                 first=fields(depth, "one"), second=fields(depth, "other"),
                 static=fields(depth, "hold"), analog=fields(depth, "analog"),
                 shifted=fields(depth, "pair", offset=2*np.pi/n))
    assert torch.equal(waves["pair"], fields(depth, "pair"))
    assert torch.equal(waves["shifted"], waves["pair"].roll(-1, 0))
    results = []
    for s in (1, 2, 3):
        model = Router()
        model.load_state_dict({k: torch.tensor(v) for k,v in weights[f"hyp:{s}"].items()})
        model.radius.fill_(.8)
        for copies in COPIES:
            for placement in (5201, 5202, 5203):
                old = score(model, depth, "hyp", copies, s, .5, placement=placement,
                            use_phase=False, cone=25)
                _, d = layout(depth, "hyp", copies, placement, .5, False, 25)
                links = model.links(d, copies)
                arms = dict(labels={k: old[k] for k in ("fresh", "changed")})
                for name, field in waves.items():
                    arms[name] = paired(model, links, depth, field)
                results.append(dict(seed=s, density=copies/2, placement=placement, arms=arms))
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    rows = run()
    with args.out.open("x") as f:
        json.dump(rows, f, indent=1)
    for arm in rows[0]["arms"]:
        print(arm, *(sum(r["arms"][arm][k] for r in rows) for k in ("fresh", "changed")))

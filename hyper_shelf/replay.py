"""Fixed input component probes. No score or expected answer enters the material."""
from itertools import product
import numpy as np
import torch
from library import fieldpart, port
from bug.vol import Ribbon
from agent_shelf.information import branch_geometry, raw_volume_geometry


@torch.no_grad()
def response(w, seed=109, slots=None, outputs=None):
    rng = np.random.default_rng(seed)
    if "state" in w:
        field = fieldpart.FieldPart(0, w["sheets"], w["H"])
        field.load_state_dict(w["state"])
        w = fieldpart.bake(field, seed=seed)
    if "base" in w:
        strip = port.Strip([None if s=="F" else w for s in (slots or "FPP")])
        h = strip.zeros(1)
        out = []
        for t in range(12):
            fields = [[np.sin(t+i), np.cos(t+i)] for i in range(len(strip.fidx))]
            h, arrows = strip.step(h, torch.tensor([fields], dtype=torch.float32))
            out.append(arrows[0, outputs or [1,2]])
        return torch.stack(out).numpy()
    if "gin" in w:
        # The untyped drive/readout path only, without the habit link rule.
        ring = Ribbon([w], [0]*6, loop=True)
        return torch.stack([ring.step(torch.Tensor(rng.uniform(-1,1,(1,6,ring.C))))
                            for _ in range(12)]).numpy()
    if "curves" in w:
        if len(w["bias"]) == 40:
            geom = raw_volume_geometry
            s, c = np.indices((8,128)).reshape(2,-1)
            x = np.column_stack([2*((c[:,None] >> np.arange(7)) & 1)-1, np.eye(8)[s]])
        else:
            geom = branch_geometry
            x = np.array(list(product((-1,1), repeat=3)))
        h = np.tanh(x @ (geom.links(rng, 1) @ w["curves"].numpy()) + w["bias"].numpy())
        return h.mean(0) @ w["read"].numpy()
    # walk/tentfield.py, isolated layer inputs.
    head = "th" in w
    x = torch.Tensor(rng.uniform(-1,1,(12,48 if head else 30)))
    for layer in (("f.0", "f.2") if head else ("l1", "l2")):
        x = torch.tanh(torch.nn.functional.linear(x, w[layer+".weight"], w[layer+".bias"]))
    if head:
        x = x @ torch.stack((w["th"].cos(), w["th"].sin()), 1)/8
    return x.numpy()


def check(p):
    original = response(p.source)
    assert np.array_equal(original, response(p.weights(True)))
    after = response(p.weights())
    assert np.isfinite(after).all()
    result = dict(output_max=float(abs(after-original).max()))
    if "curves" in p.source:
        def decode(z):
            if z.ndim == 1:
                return z > 0
            return np.column_stack((z[:,:8].argmax(1), z[:,8:].argmax(1)))
        result["changed_decisions"] = int(np.count_nonzero(decode(original) != decode(after)))
    return result

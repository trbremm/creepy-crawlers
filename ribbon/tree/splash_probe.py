"""A finite impulse in a settled hand tree. Run with python ribbon/tree/splash_probe.py."""
import json
import os
os.environ["MODE"] = "drum"
import numpy as np
import torch
import handtree_eig as H


def probe(g, settle_ticks, seeds=(101, 202, 303)):
    depth, size = 7, 100
    ph = H.phi(depth)
    twists, inputs, nodes = [], [], []
    for seed in seeds:
        rng = np.random.default_rng(seed)
        twists.append(H.T.flips(rng, size, depth))
        inputs.append(torch.tensor(rng.integers(0, 2, (size, 128)), dtype=torch.float64))
        nodes.extend(rng.integers(63, 127, size))
    f, bits = torch.cat(twists), torch.cat(inputs)
    target = H.T.targets(bits[:, None], f, depth)[:, 0]
    base = H.settle(bits, f, depth, g, 1., settle_ticks, ph)
    h = torch.stack([base, base])
    h[1, torch.arange(len(nodes)), nodes] *= -1
    sig = 1 - 2*f.double()
    c = torch.arange(1, 127)
    parent, sibling = (c-1)//2, c + 2*(c%2)-1
    assert (ph[parent] > ph[c]).all()
    norms = []
    for tick in range(61):
        norms.append((h[1]-h[0]).norm(dim=1))
        if tick == 60:
            break
        # Both arms continue with the same handtree_eig.settle rule.
        signed = h*sig
        field = 2 + 2*signed[:, :, 1::2] + 2*signed[:, :, 2::2]
        field[:, :, 1:] += (1-g)*sig[:, c]*(-1-signed[:, :, sibling]+2*h[:, :, parent])
        h[:, :, :127] = .5*h[:, :, :127] + .5*field.tanh()
    torch.testing.assert_close(h[0], H.settle(bits, f, depth, g, 1., settle_ticks + 60, ph))
    d = torch.stack(norms)
    valid = d[0] >= 1e-8
    ratio = d / d[0].clamp_min(1e-8)
    peak, where = ratio.max(0)
    amp = valid & (peak > 1.05)
    recovered = valid & (ratio[-1] < .01)
    signs = ((h[1] > 0) != (h[0] > 0)).any(1)
    best = int(peak.argmax())
    return dict(feedback=1-g, settle_ticks=settle_ticks, valid=int(valid.sum()),
                correct=int(((base>0)==target).all(1).sum()),
                amplified=int(amp.sum()), recovered=int(recovered.sum()),
                both=int((amp & recovered).sum()), different_sign=int(signs.sum()),
                wrong_after_switch=int((signs & ((h[1]>0)!=target).any(1)).sum()),
                peak=float(peak[best]), tick=int(where[best]), case=best,
                trace=[round(float(ratio[t,best]), 6) for t in (0,1,2,3,4,5,10,20,60)])


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--fresh", action="store_true")
    seeds = (417, 518, 619) if parser.parse_args().fresh else (101, 202, 303)
    print(json.dumps([probe(g, t, seeds) for t in (210, 1) for g in (0., .25, 1.)], indent=2))

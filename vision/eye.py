"""Eye ring for the vision schools (vision/PLAN.md, LOG 2026-12-08, vision plan entry).
N ommatidia at bearings phi_i = 2 pi i / N (0 = straight ahead, + = left). The volume is one shared slice part (bug/leg.Part: 16 points,
places and listener curves learned) repeated once per ommatidium and closed into a ring (bug/vol.Ribbon, loop=True). Slice i hears b_i.
Its read-out o_i. The eye's output is the field-port arrow taken over the eye, m = (2/N) sum_i o_i (cos phi_i, sin phi_i), which returns
m exactly at any N when o_i = m_x cos phi_i + m_y sin phi_i (the port's own pattern). Scalars (dip code) are read as the mean of o_i."""
import os, sys, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); BUG = os.path.join(HERE, '..', 'bug')
if BUG not in sys.path: sys.path.insert(0, BUG)
import vol as V, leg
torch.set_num_threads(int(os.environ.get('THREADS', '1')))
W2, K = V.W2, V.K
os.makedirs(f'{HERE}/runs', exist_ok=True); os.makedirs(f'{HERE}/results', exist_ok=True)


def Part(seed, cin=1, cout=1): return leg.Part(seed, cin, cout)


def phis(N): return 2 * math.pi * torch.arange(N) / N


MIRROR = int(os.environ.get('MIRROR', '0'))
DERIV = int(os.environ.get('DERIV', '0'))


def inputs(x):
    """x [B, T, N] -> per-slice input channels [B, T, N, C]: brightness, and with DERIV=1 also its change since the last tick
    (a high-pass photoreceptor, as the insect lamina)"""
    if not DERIV: return x[..., None]
    d = torch.cat([torch.zeros_like(x[:, :1]), x[:, 1:] - x[:, :-1]], 1); return torch.stack([x, 4 * d], -1)


def mirror_idx(N): return (-torch.arange(N)) % N


def run(p, x, noise=0.0, mirror=None):
    """p: part params; x [B, T, N] brightness per ommatidium -> read-outs [B, T, N] (one per slice, read-out 0).
    mirror=1 (or MIRROR=1): the eye is the part's ring and its mirror image side by side (the same ring run on the reflected scene, read
    back reflected); the read-out is their mean, so the eye has no handedness."""
    mirror = MIRROR if mirror is None else mirror
    xin = inputs(x)
    if mirror:
        mi = mirror_idx(x.shape[-1]); xin = torch.cat([xin, xin[:, :, mi]], 0)
    B, T, N, C = xin.shape; R = V.Ribbon([p], [0] * N, loop=True, B=B); out = []
    for t in range(T): out.append(R.step(xin[:, t], noise)[..., 0])
    o = torch.stack(out, 1)
    if mirror: b = B // 2; o = 0.5 * (o[:b] + o[b:][:, :, mi])
    return o


def arrow(o):
    """read-outs [..., N] -> field arrow [..., 2]"""
    N = o.shape[-1]; ph = phis(N); return torch.stack([(o * torch.cos(ph)).sum(-1), (o * torch.sin(ph)).sum(-1)], -1) * (2.0 / N)


def angdiff(a, b): return torch.remainder(a - b + math.pi, 2 * math.pi) - math.pi


def save(net, name): torch.save(dict(state=net.state_dict()), f'{HERE}/runs/{name}.pt')


def load(name, seed, cin=1, cout=1):
    net = Part(seed, cin, cout); net.load_state_dict(torch.load(f'{HERE}/runs/{name}.pt', map_location='cpu')['state']); return net.params(True)

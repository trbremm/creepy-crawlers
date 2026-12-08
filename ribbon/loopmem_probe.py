"""Is the loop memory general, or tuned to the trained patterns?   python loopmem_probe.py  -> results/loopmem_probe.json
Nothing is trained. Every trained loopmem volume (runs/loopmem_<mode>_<seams>_s<seed>.pt) is shown patterns it never saw:
  trained   - as in training (waves of 8, 4, 2 slices, equal size, random phases): must equal loopmem.py's own test;
  randsize  - the same three waves, each with a random size (normal);
  otherwave - four waves the volume never saw: 1, 3, 5, 7 whole waves round the loop (lengths 16, 5.3, 3.2, 2.3 slices);
  allwaves  - every wave the loop holds, 1 to 8 whole waves round it, random sizes and phases (a random smooth loop pattern);
  points    - every point its own random value (hold only: it cannot be moved by half a slice).
Kept = 1 - squared error / variance, at waits 20 and 320, noise 0.05 as in training."""
import os, sys, json, math, glob
os.environ.setdefault('D', '4'); os.environ.setdefault('AXIS', '1')
import torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import loopmem as L, wave2 as W2
T, K, D = L.T, L.K, L.D


def waves(ks, sizes, phases):
    """-> field(s, shift) (B, N) with unit variance in expectation"""
    ks = torch.tensor(ks, dtype=torch.float32); norm = math.sqrt((sizes ** 2).sum(1).mean() / 2)
    return lambda s, sh: (sizes[:, None, :] * torch.cos(2 * math.pi * ks * (s[None, :, None] - sh[:, None, None]) / T + phases[:, None, :])).sum(-1) / norm


@torch.no_grad()
def run(net, field, G, mode, seams):
    I, J, bd, ax, N, s = L.bands(net, seams); s = s.detach(); Bn = 200
    Ws = torch.zeros(8, N, N); w = torch.cat([bd, bd * ax[:, None]], 1).T
    Ws = Ws.index_put((torch.arange(8)[:, None].expand(8, len(I)), I[None].expand(8, -1), J[None].expand(8, -1)), w)
    Wbig = torch.einsum('kij,kde->idje', Ws, torch.cat([net.B, net.G], 0)).reshape(N * D, N * D)
    gin = net.gin.repeat(T, 1, 1); bias = net.bias.repeat(T, 1); grec = net.grec.repeat(T, 1); ro = net.ro.repeat(T, 1)
    shown = field(s, torch.zeros(Bn)); store = gin[None, :, :, 0] * shown[..., None] + gin[None, :, :, 1] + bias; recall = grec + bias; idle = bias[None].expand(Bn, N, D)
    h = torch.zeros(Bn, N, D); kinds = ['A'] * 3 + ['.'] * G + ['R'] * 4; kept = 0
    for st, kd in enumerate(kinds):
        heard = (h.reshape(Bn, -1) @ Wbig.T).reshape(Bn, N, D); dr = store if kd == 'A' else (recall if kd == 'R' else idle)
        h = (1 - W2.ALPHA) * h + W2.ALPHA * torch.tanh(h @ net.A.T + heard + dr) + W2.NOISE * torch.randn(Bn, N, D)
        if kd == 'R' and st >= len(kinds) - 2:
            tg = field(s, torch.full((Bn,), L.V * (st - 2) if mode == 'travel' else 0.0)); y = (h * ro).sum(-1) + net.c
            kept += float(1 - ((y - tg) ** 2).mean() / tg.var()) / 2
    return kept


def main():
    res = {}
    for p in sorted(glob.glob(f'{HERE}/runs/loopmem_*_s[123].pt')):
        name = os.path.basename(p)[:-3]; _, mode, seams, sd = name.split('_'); seed = int(sd[1:])
        net = L.make_net(seed); net.load_state_dict(torch.load(p)['state']); seamset = L.seam_set(seams); r = {}
        for G in (20, 320):
            g = torch.Generator().manual_seed(4242 + G); torch.manual_seed(4242 + G); B = 200
            sets = dict(trained=waves([2, 4, 8], torch.ones(B, 3), 2 * math.pi * torch.rand(B, 3, generator=g)),
                        randsize=waves([2, 4, 8], torch.randn(B, 3, generator=g), 2 * math.pi * torch.rand(B, 3, generator=g)),
                        otherwave=waves([1, 3, 5, 7], torch.ones(B, 4), 2 * math.pi * torch.rand(B, 4, generator=g)),
                        allwaves=waves(list(range(1, 9)), torch.randn(B, 8, generator=g), 2 * math.pi * torch.rand(B, 8, generator=g)))
            if mode == 'hold': pn = torch.randn(B, T * K, generator=g); sets['points'] = lambda s, sh, pn=pn: pn
            for nm, f in sets.items(): r[f'{nm}_g{G}'] = run(net, f, G, mode, seamset)
        res[name] = r; print(name, ' '.join(f'{k} {v:.2f}' for k, v in r.items()), flush=True)
    json.dump(res, open(f'{HERE}/results/loopmem_probe.json', 'w'), indent=1)


if __name__ == '__main__':
    main()

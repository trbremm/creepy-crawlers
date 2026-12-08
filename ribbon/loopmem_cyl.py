"""Is the loop what stops the fading? (owner, 2026-12-07: "test the cylinder")   python loopmem_cyl.py -> results/loopmem_cyl.json
Nothing is trained here. The holding volumes trained on the plain loop (runs/loopmem_hold_none_s<seed>.pt) and on the open cylinder
(runs/loopmem_hold_none_s<seed>_open.pt, loopmem.py with OPEN=1) are tested on other shapes made of the same points:
  loop16 (the trained loop), open16 (the loop cut at one join: no point hears across it), loop8 / loop32 / loop64 (shorter and longer
  loops), open64 (a long open cylinder).
Patterns: `trained` (waves of 8, 4, 2 slices, equal size, random phases; on a loop of 8 slices they still fit) and `smooth` (every wave
from the longest that fits the length down to 2 slices, random sizes and phases). Kept = 1 - squared error / variance at waits 20 and 320,
over all points, and separately over the 2 slices at each end of an open cylinder (`ends`) and the rest (`inside`)."""
import os, sys, json, math
os.environ.setdefault('D', '4'); os.environ.setdefault('AXIS', '1')
import torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import loopmem as L, wave2 as W2
K, D = L.K, L.D
SHAPES = dict(loop16=(16, 0), open16=(16, 1), loop8=(8, 0), loop32=(32, 0), loop64=(64, 0), open64=(64, 1))


@torch.no_grad()
def run(net, field, G, Bn=200):
    T = L.T; I, J, bd, ax, N, s = L.bands(net, {}); s = s.detach()
    Ws = torch.zeros(8, N, N); w = torch.cat([bd, bd * ax[:, None]], 1).T
    Ws = Ws.index_put((torch.arange(8)[:, None].expand(8, len(I)), I[None].expand(8, -1), J[None].expand(8, -1)), w)
    Wbig = torch.einsum('kij,kde->idje', Ws, torch.cat([net.B, net.G], 0)).reshape(N * D, N * D)
    gin = net.gin.repeat(T, 1, 1); bias = net.bias.repeat(T, 1); grec = net.grec.repeat(T, 1); ro = net.ro.repeat(T, 1)
    tg = field(s); store = gin[None, :, :, 0] * tg[..., None] + gin[None, :, :, 1] + bias; recall = grec + bias; idle = bias[None].expand(Bn, N, D)
    h = torch.zeros(Bn, N, D); kinds = ['A'] * 3 + ['.'] * G + ['R'] * 4; ys = []
    for st, kd in enumerate(kinds):
        heard = (h.reshape(Bn, -1) @ Wbig.T).reshape(Bn, N, D); dr = store if kd == 'A' else (recall if kd == 'R' else idle)
        h = (1 - W2.ALPHA) * h + W2.ALPHA * torch.tanh(h @ net.A.T + heard + dr) + W2.NOISE * torch.randn(Bn, N, D)
        if kd == 'R' and st >= len(kinds) - 2: ys.append((h * ro).sum(-1) + net.c)
    sl = torch.arange(N) // K; ends = (sl < 2) | (sl >= T - 2); out = {}
    for nm, m in (('all', torch.ones(N, dtype=torch.bool)), ('ends', ends), ('inside', ~ends)):
        out[nm] = sum(float(1 - ((y[:, m] - tg[:, m]) ** 2).mean() / tg.var()) for y in ys) / len(ys)
    return out


def field(kind, T, g, B=200):
    lam = [8.0, 4.0, 2.0] if kind == 'trained' else [T / k for k in range(1, T // 2 + 1)]
    lam = torch.tensor(lam); n = len(lam); size = torch.ones(B, n) if kind == 'trained' else torch.randn(B, n, generator=g); ph = 2 * math.pi * torch.rand(B, n, generator=g)
    norm = math.sqrt((size ** 2).sum(1).mean() / 2)
    return lambda s: (size[:, None, :] * torch.cos(2 * math.pi * s[None, :, None] / lam + ph[:, None, :])).sum(-1) / norm


def main():
    torch.set_num_threads(int(os.environ.get('THREADS', '4'))); res = {}
    for trained_on, suffix in (('loop', ''), ('open', '_open')):
        for seed in (1, 2, 3):
            net = L.make_net(seed); net.load_state_dict(torch.load(f'{HERE}/runs/loopmem_hold_none_s{seed}{suffix}.pt')['state'])
            for shape, (T, op) in SHAPES.items():
                L.T, L.OPEN = T, op
                for kind in ('trained', 'smooth'):
                    for G in (20, 320):
                        g = torch.Generator().manual_seed(5000 + G); torch.manual_seed(5000 + G)
                        r = run(net, field(kind, T, g), G); res[f'{trained_on}_s{seed}_{shape}_{kind}_g{G}'] = r
                        print(f'trained on {trained_on} seed {seed} tested {shape:6s} {kind:7s} wait {G:3d}: kept {r["all"]:.2f} (ends {r["ends"]:.2f} inside {r["inside"]:.2f})', flush=True)
    json.dump(res, open(f'{HERE}/results/loopmem_cyl.json', 'w'), indent=1)


if __name__ == '__main__':
    main()

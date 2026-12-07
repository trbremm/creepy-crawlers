"""Route volume with the links between layers decided by position (substitution plan, LOG 2026-12-07 00:26).
  KS=5,8,16 NS=8,16 TAG=_short_pos SEED=1 python routevol_pos.py     -> runs/routevol_<seed>_short_pos.pt (training as routevol.py)
  KS=5,8,16 NS=8,16 python routevol_pos.py compare                    -> results/routevol_pos_compare.json
What was labelled in routevol.py: a cell had one learned message function for its own layer, ANOTHER for the cell above it and ANOTHER for
the four cells below it. Here there is ONE message function for every neighbour in another layer, above or below alike. What a cell hears
from other layers is two sums over those neighbours (all at the same distance): the plain sum, and the sum along the volume's depth axis
(a neighbour above counts plus, one below counts minus). Within a layer nothing changes: hearing there was already direction-blind (largest
and average of the linked neighbours), and the answer is a choice among neighbours scored by one shared function, which is not wiring.
(The flat route rule, routeschool.py, therefore needs no substitute: it never used a labelled direction.)"""
import os, sys, json
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import routevol as RV
from routeschool import shift, batch, hand, score, DEV
CH, HID = RV.CH, RV.HID


class VolumePos(nn.Module):
    def __init__(s):
        super().__init__(); c = lambda i, o: nn.Conv2d(i, o, 1); mlp = lambda i, o: nn.Sequential(c(i, HID), nn.Tanh(), c(HID, o))
        s.msg, s.msgx = mlp(CH, CH), mlp(CH, CH); s.upd, s.gate = mlp(5 * CH + 1, CH), mlp(5 * CH + 1, CH); s.out = mlp(2 * CH, 1)

    def forward(s, L, g, K, noise=0.0, depth=None, cut=False):
        B, _, n, _ = L.shape; D = depth or RV.DEPTH
        while D > 1 and (n % (2 ** (D - 1)) or n // 2 ** (D - 1) < 2): D -= 1
        Ls = [L]
        for _ in range(D - 1): Ls.append(RV.coarsen(Ls[-1]))
        hs = [torch.zeros(B, CH, n >> l, n >> l, device=L.device) for l in range(D)]; gs = [g[:, None]] + [torch.zeros(B, 1, n >> l, n >> l, device=L.device) for l in range(1, D)]
        for _ in range(K):
            new = []
            for l in range(D):
                h = hs[l]; m = s.msg(h); ms = torch.stack([shift(m, k) * Ls[l][:, k:k + 1] for k in range(4)], 0)
                up = F.interpolate(s.msgx(hs[l + 1]), scale_factor=2, mode='nearest') if l + 1 < D and not cut else torch.zeros_like(h)   # the one cell above
                dn = F.avg_pool2d(s.msgx(hs[l - 1]), 2) if l > 0 and not cut else torch.zeros_like(h)                                   # the four cells below
                x = torch.cat([h, gs[l], ms.max(0).values, ms.sum(0) / Ls[l].sum(1, keepdim=True).clamp(min=1), up + dn, up - dn], 1)
                z = torch.sigmoid(s.gate(x)); h = (1 - z) * h + z * torch.tanh(s.upd(x)); new.append(h + noise * torch.randn_like(h) if noise else h)
            hs = new
        h = hs[0]; lg = torch.cat([s.out(torch.cat([h, shift(h, k)], 1)) for k in range(4)], 1)
        return lg.masked_fill(L == 0, -1e9)


def compare():
    out = {}
    for seed in (1, 2, 3):
        nets = {}
        for name, cls, f in (('labelled', RV.Volume, f'routevol_{seed}_short'), ('by_position', VolumePos, f'routevol_{seed}_short_pos')):
            net = cls().to(DEV); net.load_state_dict(torch.load(f'{HERE}/runs/{f}.pt', map_location=DEV)['state']); nets[name] = net
        for n, B, Ks in ((8, 100, (5, 24)), (16, 60, (10, 20, 48)), (32, 30, (20, 24, 96))):
            rng = np.random.default_rng(2024 + n); L, g, ok, d = batch(rng, n, B)
            for K in Ks:
                r = {}
                with torch.no_grad():
                    for name, net in nets.items():
                        a = score(net(L, g, K), L, ok, d, np.random.default_rng(1)); c = score(net(L, g, K, cut=True), L, ok, d, np.random.default_rng(1)); r[name] = dict(right=a['right'], gets_there=a['gets_there'], cut_right=c['right'], cut_gets_there=c['gets_there'])
                    hd = score(hand(L, g, K), L, ok, d, np.random.default_rng(1)); r['hand'] = dict(right=hd['right'], gets_there=hd['gets_there'])
                out[f's{seed}_n{n}_K{K}'] = r
                print(f"seed {seed} {n:2d} x {n:<2d} K {K:2d}  " + '  '.join(f"{k}: right {v['right']:.3f} gets there {v['gets_there']:.2f}" + (f" (layers cut: {v['cut_right']:.3f} / {v['cut_gets_there']:.2f})" if 'cut_right' in v else '') for k, v in r.items()), flush=True)
    json.dump(out, open(f'{HERE}/results/routevol_pos_compare.json', 'w'), indent=1)


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'compare': compare()
    else: RV.Volume = VolumePos; RV.main()

"""A volume that folds its own wiring (owner: protein / DNA folding -> "Anything applicable to our volume networks" -> "Your suggestion", LOG 2026-12-05).
16 units ("residues") in a chain, each a 16x16 board map with its own 3x3 local rule (self kernel) and a 3x3 link kernel for what reaches it from
other units. Each unit has a POSITION in a 2-D fold space; unit j's activity reaches unit i with strength A_ij = exp(-d_ij^2 / (2 sigma^2)) (d = distance
in fold space). The board enters ONLY at unit 0; the answer (next Life step) is read ONLY at unit 15; 5 settles. A straight chain cannot carry
information 15 units in 5 settles; folding the chain so its ends meet can.
Protein physics on the positions (fold arm): backbone (consecutive units held 1 apart) and excluded volume (non-consecutive units not closer than 0.8).
Link reach sigma anneals 2.0 -> 0.5 over the first 60% of training (with a short reach from the start, distant units would have no link and no pull),
then stays 0.5 (link strength scaled so a neighbour 1 apart links at 1.0; a unit 2 apart then gets 0.0025; capped at 2). All arms share the schedule.
Arms: fold (positions learned, start on a straight line + small noise); chain (positions fixed on the line); all (every pair linked at 1.0, the ceiling).
(First version, smoke test only: links scaled 0.14 for a neighbour; even all-to-all barely learned in 750 steps.)
  KIND=fold SEED=1 DEV=cuda python fold.py   -> runs/fold_<kind>_<seed>.pt, results/fold_<kind>_<seed>.json"""
import os, json, time
import numpy as np, torch, torch.nn as nn, torch.nn.functional as Fn
import spatial as S
torch.set_num_threads(2)
E = os.environ.get
L, H, T = 16, S.H, 5


class Fold(nn.Module):
    def __init__(s, kind, seed):
        super().__init__(); g = torch.Generator().manual_seed(seed); r = lambda *sh, sc=0.3: nn.Parameter(torch.randn(*sh, generator=g) * sc)
        s.kind = kind; s.ks, s.kl, s.b = r(L, 3, 3), r(L, 3, 3), r(L, sc=0.1); s.win, s.wo, s.bo = r(1, sc=1.0), r(1, sc=1.0), nn.Parameter(torch.zeros(1))
        z0 = torch.stack([torch.arange(L).float(), torch.zeros(L)], 1) + 0.05 * torch.randn(L, 2, generator=g)
        if kind == 'fold': s.z = nn.Parameter(z0)
        else: s.register_buffer('z', z0)
        s.sigma = 2.0
    def A(s):
        if s.kind == 'all': return 1 - torch.eye(L, device=s.ks.device)
        d2 = ((s.z[:, None] - s.z[None]) ** 2).sum(2); return torch.exp(-(d2 - 1) / (2 * s.sigma ** 2)).clamp(max=2.0) * (1 - torch.eye(L, device=d2.device))   # a neighbour 1 apart links at 1.0
    def forward(s, board):
        B = board.shape[0]; x = board.new_zeros(B, L, H, H); A = s.A(); drive = torch.zeros(B, L, H, H, device=board.device); drive[:, 0] = (2 * board - 1) * s.win
        for _ in range(T):
            mix = torch.einsum('ij,bjhw->bihw', A, x); p = lambda u: Fn.pad(u, (1, 1, 1, 1), mode='circular')
            x = torch.tanh(Fn.conv2d(p(x), s.ks[:, None], groups=L) + Fn.conv2d(p(mix), s.kl[:, None], groups=L) + s.b.view(1, L, 1, 1) + drive)
        return x[:, -1] * s.wo + s.bo
    def physics(s):
        if s.kind != 'fold': return torch.zeros((), device=s.ks.device)
        d = torch.cdist(s.z, s.z); i = torch.arange(L - 1)
        backbone = ((d[i, i + 1] - 1) ** 2).sum(); far = torch.triu(torch.ones(L, L, device=d.device), 2).bool()
        return backbone + (Fn.relu(0.8 - d[far]) ** 2).sum()


@torch.no_grad()
def error(m):
    X, Y = S.TEST['soup']; pr = (m(S.tt(X)) > 0).cpu().numpy(); return 100 * float((pr != Y)[S.ACTIVE['soup']].mean())


def main():
    kind, seed, steps = E('KIND', 'fold'), int(E('SEED', '1')), int(E('STEPS', '3000')); name = f'fold_{kind}_{seed}' + E('TAG', '')
    if os.path.exists(f'results/{name}.json'): print('exists', name); return
    torch.manual_seed(seed); m = Fold(kind, seed).to(S.DEV); opt = torch.optim.Adam(m.parameters(), 3e-3); rng = np.random.default_rng(seed); t0 = time.time(); hist = []
    print(json.dumps(dict(kind=kind, seed=seed, steps=steps, nparams=sum(p.numel() for p in m.parameters()))), flush=True)
    for it in range(steps + 1):
        S0 = float(E('SIG0', '2.0')); m.sigma = max(0.5, S0 - (S0 - 0.5) * it / (0.6 * steps))   # SIG0: starting reach (LOG 2026-12-05 16:45: 2.0 gave distant units no pull)
        if E('BRIDGE'):   # reviewer 2026-12-05: never shrink below the reach at which the two ends still link at 0.05, so reach shrinks only as fast as the chain folds
            with torch.no_grad(): dz2 = float(((m.z[0] - m.z[-1]) ** 2).sum())
            m.sigma = max(m.sigma, float(np.sqrt(max(dz2 - 1, 0) / (2 * np.log(20)))))
        if it % 250 == 0:
            e = error(m); dz = float((m.z[0] - m.z[-1]).norm()); hist.append(dict(step=it, err=e, end_to_end=dz, sigma=m.sigma))
            print(f'step {it:5d}  error {e:6.2f}% (active cells, soups)  end-to-end distance {dz:5.2f}  reach {m.sigma:.2f}  {time.time() - t0:5.0f}s', flush=True)
        if it == steps: break
        X, Y = S.data('soup', 64, rng); loss = Fn.binary_cross_entropy_with_logits(m(S.tt(X)), S.tt(Y)) + m.physics()
        opt.zero_grad(); loss.backward(); opt.step()
    torch.save(dict(state=m.state_dict(), kind=kind, z=m.z.detach().cpu()), f'runs/{name}.pt')
    A = m.A().detach().cpu().numpy(); out = dict(err=error(m), end_to_end=float((m.z[0] - m.z[-1]).norm()), z=m.z.detach().cpu().numpy().round(3).tolist(),
                                                 links_over_0_05=int((A > 0.05).sum() // 2), link_0_15=float(A[0, -1]))
    json.dump(dict(config=dict(kind=kind, seed=seed, steps=steps), history=hist, test=out, seconds=round(time.time() - t0)), open(f'results/{name}.json', 'w'), indent=1)
    print(f"--- {name}: error {out['err']:.2f}%  end-to-end {out['end_to_end']:.2f}  links > 0.05: {out['links_over_0_05']}  link input-output {out['link_0_15']:.3f}", flush=True)


if __name__ == '__main__':
    main()

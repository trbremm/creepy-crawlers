"""Extrapolation school (owner: "That's the extrapolation cognitive skill" -> "Go", LOG 2026-12-05). Follows the permanence school, where the
shared sheet carried "where" for free but did not keep a hidden dot moving and did not handle speeds faster than practised.
Lesson under test: if a shared local rule can move activity IN PROPORTION to a carried speed (rather than memorising speeds), it should extrapolate:
to faster dots, stronger acceleration, longer covers, and unseen places.
  KIND=motion SEED=1 python extrapschool.py   (KIND motion | sheet | gru)  -> runs/extrap_<kind>_<seed>.pt, results/extrap_<kind>_<seed>.json
World: as permschool.py (1-D retina of 48 cells, bump + noise, covers, bounce inside the half), plus a constant ACCELERATION a (cells/step^2) on
the dot. Task: the map of the dot's position 5 steps ahead (MSE). Training only in the left half, graded easy first: speeds up to 1.0 (ramping
from 0.4), acceleration |a| <= 0.03 from 30% of training, covers growing from 0 to 4 cells between 30% and 70%. Episodes 40 steps.
Models (read-out shared by all cells in both sheets; 3 settles per step, so a bump can move up to 3 cells per step):
  motion  the shared local rule's inputs also include products of a cell's own channels with its neighbours' differences, h * (h_right - h_left),
          so it can move a bump in proportion to a carried quantity (advection), not only by fixed amounts.
  sheet   the same without the products (the permanence school's sheet, now with 3 settles).
  gru     a plain recurrent net (128 units) on the whole retina.
Exams (1000 episodes; peak error vs the true future position, steps 10-40; hidden-step error; found again 3 steps after a cover):
  trained (left half, speeds <= 1, |a| <= 0.03, covers <= 4); faster 1.3-1.6; acceleration 0.06; covers 8 and 12; right half; right half + faster."""
import os, sys, json, time
import numpy as np, torch, torch.nn as nn, torch.nn.functional as Fn
HERE = os.path.dirname(os.path.abspath(__file__))
E = os.environ.get
DEV = 'cuda' if torch.cuda.is_available() and not E('CPU') else 'cpu'
N, T, AH, C, SETTLES = 48, 40, 5, 8, 3


def world(B, lo=4, hi=18, vmin=0.2, vmax=1.0, amax=0.0, aexact=None, cover=(0, 0), half='left', gen=None):
    g = gen or torch.Generator().manual_seed(int(torch.randint(0, 2 ** 31, (1,)))); R = lambda *s: torch.rand(*s, generator=g)
    v0 = (vmin + (vmax - vmin) * R(B)) * torch.where(R(B) < 0.5, -1.0, 1.0)
    acc = (aexact * torch.where(R(B) < 0.5, -1.0, 1.0)) if aexact is not None else (2 * R(B) - 1) * amax
    span = (0.0, 23.0) if half == 'left' else (24.0, 47.0); a, b = span; Ls = b - a
    p = a + lo + (hi - lo) * R(B); v = v0.clone(); P = []
    for t in range(T + AH):                                                                   # step the dot with acceleration and bounces
        P.append(p.clone()); v = v + acc; p = p + v
        lo_hit = p < a; hi_hit = p > b; p = torch.where(lo_hit, 2 * a - p, torch.where(hi_hit, 2 * b - p, p)); v = torch.where(lo_hit | hi_hit, -v, v)
        v = v.clamp(-2.5, 2.5)
    P = torch.stack(P, 1); cells = torch.arange(N).float(); bump = lambda pos: torch.exp(-0.5 * (cells[None, None] - pos[..., None]) ** 2)
    X, Y = bump(P[:, :T]), bump(P[:, AH:AH + T])
    cw = (cover[0] + (cover[1] - cover[0] + 1) * R(B)).long().clamp(max=cover[1]) if cover[1] > 0 else torch.zeros(B, dtype=torch.long)
    cs = (a + 6 + (Ls - 12 - cw.float()).clamp(min=0) * R(B)).long(); hid = (cells[None] >= cs[:, None].float()) & (cells[None] < (cs + cw)[:, None].float())
    X = X * (~hid)[:, None, :] + 0.1 * torch.randn(X.shape, generator=g); vis = ~hid.gather(1, P[:, :T].round().long().clamp(0, N - 1))
    return X.to(DEV), Y.to(DEV), P[:, AH:AH + T].to(DEV), vis.to(DEV)


class Sheet(nn.Module):
    def __init__(s, motion=True):
        super().__init__(); s.motion = motion; nf = 3 * C + 3 + (C if motion else 0)
        s.W = nn.Parameter(torch.randn(C, nf) * 0.2); s.b = nn.Parameter(torch.zeros(C)); s.lk = nn.Parameter(torch.tensor(0.0))
        s.ro = nn.Parameter(torch.randn(C) * 0.3); s.rb = nn.Parameter(torch.zeros(1))
    def forward(s, X):
        B = X.shape[0]; h = torch.zeros(B, N, C, device=X.device); out = []
        for t in range(X.shape[1]):
            x = X[:, t]; xin = torch.stack([Fn.pad(x, (1, 0))[:, :-1], x, Fn.pad(x, (0, 1))[:, 1:]], 2)
            for _ in range(SETTLES):
                hl = Fn.pad(h, (0, 0, 1, 0))[:, :-1]; hr = Fn.pad(h, (0, 0, 0, 1))[:, 1:]; feats = [hl, h, hr, xin]
                if s.motion: feats.append(h * (hr - hl))                                     # own state x neighbour slope: transport in proportion to a carried quantity
                h = h + torch.sigmoid(s.lk) * (torch.tanh(torch.cat(feats, 2) @ s.W.T + s.b) - h)
            out.append((h * s.ro).sum(2) + s.rb)
        return torch.stack(out, 1)


class GRU(nn.Module):
    def __init__(s): super().__init__(); s.g = nn.GRU(N, 128, batch_first=True); s.o = nn.Linear(128, N)
    def forward(s, X): return s.o(s.g(X)[0])


def make(kind): return Sheet(True) if kind == 'motion' else Sheet(False) if kind == 'sheet' else GRU()


@torch.no_grad()
def exam(m, n=1000, **kw):
    X, Y, F, vis = world(n, gen=torch.Generator().manual_seed(4242), **kw); peak = m(X).argmax(2).float(); err = (peak - F).abs()[:, 10:]; hid = ~vis[:, 10:]
    out = dict(err=float(err.mean()), err_hidden=float(err[hid].mean()) if hid.any() else float('nan'))
    leave = (~vis[:, :-1]) & vis[:, 1:]; ok = cnt = 0
    for b, t in leave.nonzero().tolist():
        if t + 4 < T: cnt += 1; ok += int((peak[b, t + 4] - F[b, t + 4]).abs() < 2)
    out['found'] = ok / cnt if cnt else float('nan'); return out


def main():
    kind, seed, steps = E('KIND', 'motion'), int(E('SEED', '1')), int(E('STEPS', '3000')); name = f'extrap_{kind}_{seed}'
    if os.path.exists(f'{HERE}/results/{name}.json'): print('exists', name); return
    torch.manual_seed(seed); m = make(kind).to(DEV); n = sum(p.numel() for p in m.parameters()); opt = torch.optim.Adam(m.parameters(), 3e-3); t0 = time.time(); hist = []
    print(json.dumps(dict(kind=kind, seed=seed, steps=steps, nparams=n, device=DEV, settles=SETTLES)), flush=True)
    for it in range(steps + 1):
        fr = it / steps; vmax = min(1.0, 0.4 + 0.6 * fr / 0.3); amax = 0.03 if fr >= 0.3 else 0.0; cw = int(np.clip((fr - 0.3) / 0.4, 0, 1) * 4)
        if it % 500 == 0:
            ev = exam(m, 300, amax=0.03, cover=(0, 4)); hist.append(dict(step=it, **ev)); print(f"step {it:5d}  error {ev['err']:.2f} (hidden {ev['err_hidden']:.2f}, found {ev['found']:.0%})  {time.time() - t0:5.0f}s", flush=True)
        if it == steps: break
        X, Y, *_ = world(128, vmax=vmax, amax=amax, cover=(0, cw)); loss = ((m(X) - Y) ** 2).mean(); opt.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_(m.parameters(), 1.0); opt.step()
    torch.save(dict(state=m.state_dict(), kind=kind), f'{HERE}/runs/{name}.pt')
    ex = dict(trained=exam(m, amax=0.03, cover=(0, 4)), faster=exam(m, vmin=1.3, vmax=1.6, cover=(0, 4)), accel_0_06=exam(m, aexact=0.06, cover=(0, 4)),
              cover_8=exam(m, amax=0.03, cover=(8, 8)), cover_12=exam(m, amax=0.03, cover=(12, 12)), right_half=exam(m, amax=0.03, cover=(0, 4), half='right'),
              right_half_faster=exam(m, vmin=1.3, vmax=1.6, cover=(0, 4), half='right'))
    json.dump(dict(config=dict(kind=kind, seed=seed, steps=steps, nparams=n, settles=SETTLES), history=hist, test=ex, seconds=round(time.time() - t0)), open(f'{HERE}/results/{name}.json', 'w'), indent=1)
    print(f'--- {name} ({n} numbers): ' + '  '.join(f"{k}: {v['err']:.2f} hid {v['err_hidden']:.2f} found {v['found']:.0%}" for k, v in ex.items()), flush=True)


if __name__ == '__main__':
    main()

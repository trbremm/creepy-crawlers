"""Prediction and object permanence school (owner: "Let's do the next cognitive step"; first on the cognitive list, LOG 2026-12-05).
Lesson under test: can prediction, and keeping track of something hidden, be ONE shared local rule along space, so that it carries to places,
cover widths and speeds never practised? Object permanence would then be momentum of a travelling bump of activity.
  KIND=sheet SEED=1 python permschool.py   (KIND sheet | untied | gru)  -> runs/perm_<kind>_<seed>.pt, results/perm_<kind>_<seed>.json
World: a 1-D retina of N = 48 cells; a dot at position p moving at v cells/step appears as a bump (Gaussian, width 1 cell) plus noise (sd 0.1).
Inside a COVER (a stretch of cells) the dot is invisible (input 0 there). Task, every step: the map of where the dot will be AHEAD = 5 steps later
(a bump at p + 5v), MSE. Training: dot only in the LEFT half (start 4..18, speeds 0.2..1.0 either way, episodes stop before it leaves cells
0..23), cover widths 0..4 from 40% of training on. Episodes 40 steps.
Models (output: a predicted map over the 48 cells; read-out per cell is SHARED in sheet, so nothing is tied to a position):
  sheet   48 cells x 8 channels, ONE shared local rule: each cell sees its own and its two neighbours' channels and its input (3-cell kernel);
          leaky; 2 settles per time step (so a bump can move up to 2 cells per step).   ~ 500 numbers.
  untied  the same sheet, every cell its own rule (control: does sharing matter?).
  gru     a plain recurrent net, 128 units, on the whole retina.
Exams (1000 episodes each; error = distance between the predicted peak and the true future position, steps 10..40, in cells; "found" = after
leaving a cover, the predicted peak within 2 cells of the truth 3 steps later):
  trained (left half, speeds <= 1, covers <= 4); RIGHT half (never seen); covers 8 and 12 wide; speeds 1.3-1.6 (left half); both halves at once."""
import os, sys, json, time
import numpy as np, torch, torch.nn as nn, torch.nn.functional as Fn
HERE = os.path.dirname(os.path.abspath(__file__))
E = os.environ.get
DEV = 'cuda' if torch.cuda.is_available() and not E('CPU') else 'cpu'
N, T, AH, C = 48, 40, 5, 8


def world(B, lo=4, hi=18, vmin=0.2, vmax=1.0, cover=(0, 0), half='left', gen=None):
    """-> inputs (B, T, N), targets (B, T, N), positions now (B, T), future (B, T), visible (B, T)"""
    g = gen or torch.Generator().manual_seed(int(torch.randint(0, 2 ** 31, (1,))))
    R = lambda *s: torch.rand(*s, generator=g)
    v = (vmin + (vmax - vmin) * R(B)) * torch.where(R(B) < 0.5, -1.0, 1.0)
    span = (0.0, 23.0) if half == 'left' else (24.0, 47.0) if half == 'right' else (0.0, 47.0)
    p0 = span[0] + lo + (hi - lo) * R(B) if half != 'both' else 4 + 39 * R(B)
    t = torch.arange(T + AH).float(); P = p0[:, None] + v[:, None] * t[None]
    # reflect off the ends of the span (bounce), so episodes stay inside it
    a, b = span; L = b - a; Q = (P - a) % (2 * L); P = a + torch.where(Q > L, 2 * L - Q, Q)
    cells = torch.arange(N).float()
    bump = lambda pos: torch.exp(-0.5 * (cells[None, None] - pos[..., None]) ** 2)
    X = bump(P[:, :T]); Y = bump(P[:, AH:AH + T])
    cw = (cover[0] + (cover[1] - cover[0] + 1) * R(B)).long().clamp(max=cover[1]) if cover[1] > 0 else torch.zeros(B, dtype=torch.long)
    cs = (span[0] + 6 + (L - 12 - cw.float()).clamp(min=0) * R(B)).long()
    hid = (cells[None] >= cs[:, None].float()) & (cells[None] < (cs + cw)[:, None].float())             # B, N
    X = X * (~hid)[:, None, :] + 0.1 * torch.randn(X.shape, generator=g)
    vis = ~hid.gather(1, P[:, :T].round().long().clamp(0, N - 1))
    return X.to(DEV), Y.to(DEV), P[:, :T].to(DEV), P[:, AH:AH + T].to(DEV), vis.to(DEV)


class Sheet(nn.Module):
    def __init__(s, tied=True):
        super().__init__(); G = 1 if tied else N; s.tied = tied
        s.W = nn.Parameter(torch.randn(G, C, 3 * C + 3) * 0.2); s.b = nn.Parameter(torch.zeros(G, C)); s.lk = nn.Parameter(torch.tensor(0.0))
        s.ro = nn.Parameter(torch.randn(G, C) * 0.3); s.rb = nn.Parameter(torch.zeros(G))
    def forward(s, X):
        B = X.shape[0]; h = torch.zeros(B, N, C, device=X.device); out = []
        for t in range(X.shape[1]):
            x = X[:, t]; xin = torch.stack([Fn.pad(x, (1, 0))[:, :-1], x, Fn.pad(x, (0, 1))[:, 1:]], 2)   # B, N, 3 (left, own, right input)
            for _ in range(2):
                hl = Fn.pad(h, (0, 0, 1, 0))[:, :-1]; hr = Fn.pad(h, (0, 0, 0, 1))[:, 1:]; f = torch.cat([hl, h, hr, xin], 2)   # B, N, 3C+3
                new = torch.tanh(torch.einsum('bnf,cf->bnc', f, s.W[0]) + s.b[0]) if s.tied else torch.tanh(torch.einsum('bnf,ncf->bnc', f, s.W) + s.b)
                h = h + torch.sigmoid(s.lk) * (new - h)
            out.append((h * s.ro).sum(2) + s.rb if not s.tied else (h * s.ro[0]).sum(2) + s.rb[0])
        return torch.stack(out, 1)


class GRU(nn.Module):
    def __init__(s): super().__init__(); s.g = nn.GRU(N, 128, batch_first=True); s.o = nn.Linear(128, N)
    def forward(s, X): return s.o(s.g(X)[0])


def make(kind): return Sheet(True) if kind == 'sheet' else Sheet(False) if kind == 'untied' else GRU()


@torch.no_grad()
def exam(m, n=1000, **kw):
    X, Y, P, F, vis = world(n, gen=torch.Generator().manual_seed(12345), **kw); pred = m(X)
    peak = pred.argmax(2).float(); err = (peak - F).abs()[:, 10:]
    hidden = ~vis; out = dict(err=float(err.mean()), err_hidden=float(err[hidden[:, 10:]].mean()) if hidden[:, 10:].any() else float('nan'))
    # found again: 3 steps after the dot leaves a cover
    leave = (~vis[:, :-1]) & vis[:, 1:]; ok, cnt = 0, 0
    for b, t in leave.nonzero().tolist():
        if t + 4 < T: cnt += 1; ok += int((peak[b, t + 4] - F[b, t + 4]).abs() < 2)
    out['found_after_cover'] = ok / cnt if cnt else float('nan'); return out


def main():
    kind, seed, steps = E('KIND', 'sheet'), int(E('SEED', '1')), int(E('STEPS', '3000')); name = f'perm_{kind}_{seed}'
    if os.path.exists(f'{HERE}/results/{name}.json'): print('exists', name); return
    torch.manual_seed(seed); m = make(kind).to(DEV); n = sum(p.numel() for p in m.parameters()); opt = torch.optim.Adam(m.parameters(), 3e-3); t0 = time.time(); hist = []
    print(json.dumps(dict(kind=kind, seed=seed, steps=steps, nparams=n, device=DEV)), flush=True)
    for it in range(steps + 1):
        cov = (0, 4) if it >= 0.4 * steps else (0, 0); vmax = min(1.0, 0.4 + 0.6 * it / (0.4 * steps))
        if it % 500 == 0:
            ev = exam(m, 300, cover=(0, 4)); hist.append(dict(step=it, **ev)); print(f"step {it:5d}  error {ev['err']:.2f} cells (hidden {ev['err_hidden']:.2f})  found after cover {ev['found_after_cover']:.0%}  {time.time() - t0:5.0f}s", flush=True)
        if it == steps: break
        X, Y, *_ = world(128, vmax=vmax, cover=cov); loss = ((m(X) - Y) ** 2).mean(); opt.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_(m.parameters(), 1.0); opt.step()
    torch.save(dict(state=m.state_dict(), kind=kind), f'{HERE}/runs/{name}.pt')
    ex = dict(trained=exam(m, cover=(0, 4)), right_half=exam(m, cover=(0, 4), half='right'), cover_8=exam(m, cover=(8, 8)), cover_12=exam(m, cover=(12, 12)),
              faster_1_3_to_1_6=exam(m, vmin=1.3, vmax=1.6, cover=(0, 4)), both_halves=exam(m, cover=(0, 4), half='both'), right_half_cover_8=exam(m, cover=(8, 8), half='right'))
    json.dump(dict(config=dict(kind=kind, seed=seed, steps=steps, nparams=n), history=hist, test=ex, seconds=round(time.time() - t0)), open(f'{HERE}/results/{name}.json', 'w'), indent=1)
    print(f'--- {name} ({n} numbers): ' + '  '.join(f"{k}: err {v['err']:.2f} hid {v['err_hidden']:.2f} found {v['found_after_cover']:.0%}" for k, v in ex.items()), flush=True)


if __name__ == '__main__':
    main()

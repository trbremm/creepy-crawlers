"""Why do boards of ported parts fail? (board.py, LOG 14:29)
1. Pair table: every ordered pair (X, Y) of the 12 parts as [X x 8][port][Y x 8]; exact share at 16 bits (200 sums).
2. What the port carries: activity of the 32 port neurons at the end of settling, in [X x 4][port][X x 4], for sums whose chain signal into the
   port is 0 and 1. Compared with the reference itself ([ref x 4][port][ref x 4]): distance of X's two port states from the reference's two
   states, and how far apart X's two states are (relative to the reference's).
  python board_diag.py -> results/board_diag.json"""
import os, sys, json, numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import board as BD, wave2 as W2
P0 = BD.port(); parts = {}
for f in ('add', 'sub'):
    for k in ('ported', 'bare'):
        for s in (1, 2, 3):
            net = W2.Vol(s); net.load_state_dict(torch.load(f'{HERE}/runs/board_{f}_{k}_s{s}.pt')['state']); parts[f'{f}_{k}_{s}'] = (f, BD.params(net, True))
names = list(parts); out = dict(pairs={}, port={}); MAIN = __name__ == '__main__'   # imported (board_labelled.py): only port_states is wanted
for x in (names if MAIN else []):
    for y in names:
        fx, px = parts[x]; fy, py = parts[y]
        e, b = BD.exact([P0, px, py], [(1, 8), (2, 8)], [fx] * 8 + [fy] * 8, True, 16, np.random.default_rng(3)); out['pairs'][f'{x}|{y}'] = e
@torch.no_grad()
def port_states(Ps, f):
    owner, kind, di = BD.layout([(1, 4), (1, 4)], True); g = np.random.default_rng(4); a = g.integers(0, 2, (400, 8)); b = g.integers(0, 2, (400, 8))
    c = np.zeros(400, int)
    for t in range(4):
        v = a[:, t] + b[:, t] + c if f == 'add' else a[:, t] - b[:, t] - c; c = v // 2 if f == 'add' else (v < 0).astype(int)
    T = len(owner); N = T * BD.K; h_keep = {}
    # rerun settle to get h: copy of BD.run returning h
    import types
    xin = BD.inputs(a, b, kind); sl = torch.arange(N) // BD.K; pt = torch.arange(N) % BD.K; o = torch.tensor(owner)[sl]
    st = lambda key: torch.stack([p[key] for p in Ps]); r, th, z = st('r')[o, pt], st('th')[o, pt], st('z')[o, pt]; s = sl.float() + z; I, J = BD.pairs(T)
    dz = s[J] - s[I]; dv = torch.stack([r[J] * torch.cos(th[J]) - r[I] * torch.cos(th[I]), r[J] * torch.sin(th[J]) - r[I] * torch.sin(th[I]), dz], 1)
    d = torch.sqrt((dv ** 2).sum(1) + 1e-9); win = torch.clamp(1 - (d / W2.REACH) ** 2, min=0) ** 2; bd = win[:, None] * torch.exp(-((d[:, None] - W2.CENTRES) / W2.BW) ** 2)
    w = (bd * st('B')[o[I]]).sum(1) + (bd * st('G')[o[I]]).sum(1) * dz / d; W = torch.zeros(N, N).index_put((I, J), w)
    drive = (xin.repeat_interleave(BD.K, 1) * st('gin')[o, pt]).sum(-1) + st('bias')[o, pt]; A = st('A')[o]; h = torch.zeros_like(drive)
    for _ in range(3 * T): h = (1 - W2.ALPHA) * h + W2.ALPHA * torch.tanh(A * h + h @ W.T + drive)
    ports = (o == 0).numpy(); H = h.numpy()[:, ports]
    return H[c == 0].mean(0), H[c == 1].mean(0), H[c == 0].std(0).mean(), H[c == 1].std(0).mean()
if MAIN:
    r0, r1, _, _ = port_states([P0, P0], 'add'); ref_sep = float(np.linalg.norm(r1 - r0)); print(f'reference: port states for signal 0 and 1 are {ref_sep:.2f} apart (32 neurons)')
    for x in names:
        f, p = parts[x]; m0, m1, s0, s1 = port_states([P0, p], f)
        out['port'][x] = dict(sep=float(np.linalg.norm(m1 - m0)) / ref_sep, d0=float(np.linalg.norm(m0 - r0)) / ref_sep, d1=float(np.linalg.norm(m1 - r1)) / ref_sep, spread=float((s0 + s1) / 2))
        row = [out['pairs'][f'{x}|{y}'] for y in names]
        print(f"{x:16s} port: own 0/1 states {out['port'][x]['sep']:.2f} x ref apart; from ref state 0 {out['port'][x]['d0']:.2f}, state 1 {out['port'][x]['d1']:.2f}   pairs as sender (>= .9): {sum(v >= .9 for v in row)}/12")
    print('pair table (rows send, columns receive), exact at 16 bits:'); print(' ' * 17 + ' '.join(f'{n.replace("ported","P").replace("bare","B"):>9s}' for n in names))
    for x in names: print(f'{x:16s} ' + ' '.join(f'{out["pairs"][f"{x}|{y}"]:9.2f}' for y in names))
    json.dump(out, open(f'{HERE}/results/board_diag.json', 'w'), indent=1)

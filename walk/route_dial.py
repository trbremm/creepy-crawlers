"""Scale dial for the route rule (owner, 2026-12-06: "The scale dial could be useful here? Pushing towards extrapolation").
  SEED=1 python route_dial.py  -> results/route_dial_<seed>.json
Parent: the route rule trained on 8 x 8 sheets (runs/route_<seed>.pt). Child: the parent practised FT (500) more steps on 12 x 12 sheets
(settle counts scaled with the side). The step in weight space from parent to child is taken as the SCALE DIRECTION; the dial s sets
weights = parent + s x (child - parent): s = 0 parent, 1 child, 2 and 3 pushed further the same way (towards sheets never practised).
PURE=1: dial along (scale step - same step) instead: what practising on a bigger sheet changed beyond what more practice changes.
Controls: (a) 'same': the parent practised 500 more steps on 8 x 8 (more practice, no change of scale), dialled the same way;
          (b) 'random': a random direction of the same length as the scale step.
Tests: routeschool.test (fresh 8 x 8, 16 x 16, 32 x 32 mazes at K = 3N and 6N)."""
import os, sys, json, time, copy
import numpy as np, torch, torch.nn.functional as F
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import routeschool as R
E = os.environ.get


def practise(net, n, steps, seed):
    net = copy.deepcopy(net); opt = torch.optim.Adam(net.parameters(), 1e-3); rng = np.random.default_rng(seed)
    for it in range(steps):
        L, g, ok, d = R.batch(rng, n, 48 if n == 8 else 24); K = (16, 24)[it % 2] * n // 8
        lp = F.log_softmax(net(L, g, K, noise=0.05), 1); todo = torch.tensor(d > 0, device=R.DEV)
        loss = -torch.logsumexp(lp.masked_fill(ok == 0, -1e9), 1)[todo].mean(); opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step()
    return net


def vec(net): return torch.cat([p.detach().flatten() for p in net.parameters()])
def setvec(net, v):
    i = 0
    for p in net.parameters(): n = p.numel(); p.data.copy_(v[i:i + n].view_as(p)); i += n


def main():
    seed, ft = int(E('SEED', '1')), int(E('FT', '500')); torch.manual_seed(100 + seed); t0 = time.time()
    par = R.Sheet().to(R.DEV); par.load_state_dict(torch.load(f'{HERE}/runs/route_{seed}.pt', map_location=R.DEV)['state']); p0 = vec(par)
    dirs = dict(scale=vec(practise(par, 12, ft, 7000 + seed)) - p0, same=vec(practise(par, 8, ft, 8000 + seed)) - p0)
    rnd = torch.randn_like(p0); dirs['random'] = rnd / rnd.norm() * dirs['scale'].norm()
    out = dict(config=dict(seed=seed, ft=ft, norm_parent=float(p0.norm()), norm_scale=float(dirs['scale'].norm()), norm_same=float(dirs['same'].norm()), norm_pure=float((dirs['scale'] - dirs['same']).norm()), cos_scale_same=float(F.cosine_similarity(dirs['scale'], dirs['same'], 0))), results={})
    if E('PURE'): dirs = dict(pure=dirs['scale'] - dirs['same'], scale=dirs['scale'])                # PURE=1: the scale step with the 'more practice' step taken out
    net = R.Sheet().to(R.DEV)
    for name, dv in dirs.items():
        for s in ((0, 0.5, 1, 1.5, 2, 3, 4) if name != 'random' else (1, 2)):
            if (s == 0 and name != 'scale') or (E('PURE') and name == 'scale' and s != 1): continue
            setvec(net, p0 + s * dv); r = R.test(net); out['results'][f'{name}_s{s}'] = {k: v['net'] for k, v in r.items()}
            print(f"{name:6s} s={s:<3}  " + '  '.join(f"{k} {v['net']['right']:.3f}/{v['net']['exact']:.2f}/{v['net']['arrive']:.2f}" for k, v in r.items()) + f"  {time.time() - t0:5.0f}s", flush=True)
    json.dump(out, open(f'{HERE}/results/route_dial_{seed}' + ('_pure' if E('PURE') else '') + '.json', 'w'), indent=1)


if __name__ == '__main__':
    main()

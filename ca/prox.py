"""Is the Life volume's success owed to labelled wiring? (owner, 2026-12-06: "I thought we worked with volumes and neurons proximity, not wiring";
"Are our other volumes also wired?")   python prox.py <arm> <rule> <seed> [nboards]  -> one JSON line; runs/prox_<arm>_<rule>_<seed>_<nboards>.pt
Same volume as ca.py `tied` (16 x 16 board x 8 layers, links to the 3 x 3 neighbours in the own layer and the layers above and below, 5 settles,
one rule everywhere). Only the links inside the board plane differ:
  conv - as ca.py: a separate learned weight for each of the 9 neighbour positions (a shared sense of left / right / up / down);
  iso  - proximity only: a link's weight depends on the DISTANCE alone (one weight for itself, one for the 4 neighbours at distance 1,
         one for the 4 at distance 1.41). No direction at all;
  axes - iso plus, for each of the two board axes, a part that counts a neighbour plus on one side and minus on the other
         (the owner's projections along the volume's axes; here the axis signs are fixed).
Rules: life (no direction in the rule) and shift (every cell copies its western neighbour: pure direction; a control)."""
import sys, json, time, os
import numpy as np, torch, torch.nn as nn, torch.nn.functional as Fn
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ca
torch.set_num_threads(1)
G = torch.tensor([[-1., 0., 1.]]); DX, DY = G.expand(3, 3).clone(), G.T.expand(3, 3).clone(); R2 = DX ** 2 + DY ** 2
CLS = torch.stack([(R2 == k).float() for k in (0, 1, 2)])                                   # itself, distance 1, distance 1.41
BASIS = dict(iso=CLS, axes=torch.cat([CLS, CLS[1:] * DX, CLS[1:] * DY]))                    # [nb, 3, 3]


def step(b, rule): return np.roll(b, 1, 2) if rule == 'shift' else ca.ca_step(b, rule)


def boards(rng, n, H, rule):
    if rule != 'shift': return ca.boards(rng, n, H, rule)
    b = (rng.random((n, H, H)) < rng.uniform(0.1, 0.6, (n, 1, 1))).astype(np.uint8); return b, step(b, rule)


class Vol(ca.Vol):
    def __init__(self, arm, H, D=8, T=5):
        super().__init__('tied', H, D, T); self.arm = arm
        if arm != 'conv': del self.K; self.register_buffer('basis', BASIS[arm]); self.A = nn.Parameter(torch.randn(D, D, len(BASIS[arm])) * 0.3)

    def forward(self, s):
        B, H = s.shape[0], s.shape[1]; x = s.new_zeros(B, self.D, H, H)
        K = (self.K if self.arm == 'conv' else torch.einsum('oin,nyx->oiyx', self.A, self.basis)) * self.band
        for _ in range(self.T):
            pre = Fn.conv2d(Fn.pad(x, (1, 1, 1, 1), mode='circular'), K); pre[:, 0] += self.win * (2 * s - 1); x = torch.tanh(pre + self.b)
        return torch.einsum('bdhw,d->bhw', x, self.wo) + self.bo

    def free(self):                                                                         # weights that can differ from zero
        k = 9 if self.arm == 'conv' else self.basis.shape[0]; return int(self.band.sum()) * k + 2 * self.D + 2


@torch.no_grad()
def score(m, rule, H, seed, n):
    X, Y = boards(np.random.default_rng(seed), n, H, rule); P = (m(torch.tensor(X, dtype=torch.float32)) > 0).numpy().astype(np.uint8)
    return float((P != Y).mean()), float((P == Y).all((1, 2)).mean())


def main():
    arm, rule, seed = sys.argv[1], sys.argv[2], int(sys.argv[3]); nb = int(sys.argv[4]) if len(sys.argv) > 4 and sys.argv[4] != '0' else None
    steps = int(os.environ.get('STEPS', '4000')); t0 = time.time(); rng = np.random.default_rng(seed); torch.manual_seed(seed)
    m = Vol(arm, 16); opt = torch.optim.Adam(m.parameters(), 3e-3); sch = torch.optim.lr_scheduler.CosineAnnealingLR(opt, steps)
    if nb: Xs, Ys = boards(rng, nb, 16, rule)
    for it in range(steps):
        if nb: idx = rng.integers(0, nb, 64); X, Y = Xs[idx], Ys[idx]
        else: X, Y = boards(rng, 64, 16, rule)
        loss = Fn.binary_cross_entropy_with_logits(m(torch.tensor(X, dtype=torch.float32)), torch.tensor(Y, dtype=torch.float32))
        opt.zero_grad(); loss.backward(); opt.step(); sch.step()
    r = dict(arm=arm, rule=rule, seed=seed, nboards=nb, steps=steps, free_weights=m.free()); r['cell_err'], r['board_ok'] = score(m, rule, 16, 999, 512); r['big_err'], r['big_ok'] = score(m, rule, 64, 7, 64)
    if rule != 'shift': e = ca.evaluate(m, rule); r.update(table=e['table'], rollout_med=e['rollout_med'], rollout_200=e['rollout_200'])
    r['secs'] = round(time.time() - t0); os.makedirs(f'{HERE}/runs', exist_ok=True); torch.save(m.state_dict(), f'{HERE}/runs/prox_{arm}_{rule}_{seed}_{nb}.pt'); print(json.dumps(r), flush=True)


if __name__ == '__main__':
    main()

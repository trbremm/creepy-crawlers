"""Self-designed school for HighLife: a designer edits a pool of boards toward ones the learner gets wrong (judged against the
true HighLife step), and the learner trains on half normal soups, half designer boards. Does it rediscover the hand-built
school (dead cells with 6, and 7, neighbours) without being told?
Learner: the tied volume of ca.py (594 weights), trained end to end, 4,000 steps, batch 64, as hlschool.py.
COND: mine        each step draw 5 x 32 fresh soups, keep the 32 the learner does worst on (hard-example picking, no designing)
      blind       pool of 64 boards; each step every board gets K=5 random single-cell flip proposals, a flip is kept if the
                  learner's loss on the board (vs the true next state) does not go down
      grad        the same, but flips are sampled from the gradient of the learner's loss through the learner (designing
                  'backwards' through the network)
Pool boards are reset to fresh soups at 2 per step so the pool keeps moving. Scratch and hand-school baselines are the
existing hlschool_scratch_* / hlschool_school_* runs (same learner, steps, batch, eval).
Usage: python selfschool.py COND SEED   -> results/selfschool/<cond>_<seed>.json"""
import sys, os, json, time
import numpy as np, torch, torch.nn.functional as Fn
from ca import Vol, boards, ca_step, evaluate, transfer, nparams
from hlschool import counts, probe
torch.set_num_threads(1)
H, K, T = 16, 5, 0.3


def board_loss(m, X, Y):
    return Fn.binary_cross_entropy_with_logits(m(X), Y, reduction='none').sum((1, 2))


def composition(X):
    """Share of all cells that are dead with n live neighbours (n=0..8), and alive with n."""
    n = counts(X); return [[round(float(((X == s) & (n == k)).mean()), 4) for k in range(9)] for s in (0, 1)]


def design_step(m, pool, rng, g, mode):
    B = pool.shape[0]; ar = np.arange(B)
    Xt = torch.tensor(pool, dtype=torch.float32)
    with torch.no_grad(): cur = board_loss(m, Xt, torch.tensor(ca_step(pool, 'highlife'), dtype=torch.float32)).numpy()
    for _ in range(K):
        if mode == 'grad':
            x = torch.tensor(pool, dtype=torch.float32, requires_grad=True)
            board_loss(m, x, torch.tensor(ca_step(pool, 'highlife'), dtype=torch.float32)).sum().backward()
            gain = (x.grad * (1 - 2 * x.detach())).view(B, -1)  # first-order loss increase if each cell is flipped
            idx = torch.multinomial(torch.softmax(gain / T, 1), 1, generator=g)[:, 0].numpy()
        else:
            idx = rng.integers(0, H * H, B)
        nb = pool.reshape(B, -1).copy(); nb[ar, idx] ^= 1; nb = nb.reshape(B, H, H)
        with torch.no_grad(): new = board_loss(m, torch.tensor(nb, dtype=torch.float32), torch.tensor(ca_step(nb, 'highlife'), dtype=torch.float32)).numpy()
        acc = new >= cur; pool[acc] = nb[acc]; cur[acc] = new[acc]
    return pool


def run(cond, seed, steps=4000, bs=64):
    rng = np.random.default_rng(seed); torch.manual_seed(seed); g = torch.Generator().manual_seed(seed)
    m = Vol('tied', H); opt = torch.optim.Adam(m.parameters(), 3e-3); sch = torch.optim.lr_scheduler.CosineAnnealingLR(opt, steps)
    Xe, Ye = boards(np.random.default_rng(4242), 256, H, 'highlife'); ne = counts(Xe)
    pool = boards(rng, 64, H, 'highlife')[0].copy(); curve, comp = {}, {}
    sched = int(os.environ.get('SCHED', 0))  # 1: school boards fill the whole batch for steps < A, fade out linearly to 0 at B
    A, B = int(os.environ.get('A', 1000)), int(os.environ.get('B', 3000))
    for it in range(steps):
        nb = bs // 2 if not sched else int(round(bs * (1.0 if it < A else max(0.0, 1 - (it - A) / (B - A)))))
        Xa, Ya = boards(rng, max(bs - nb, 1), H, 'highlife')
        if cond == 'mine':
            C, CY = boards(rng, K * bs // 2, H, 'highlife')
            with torch.no_grad(): l = board_loss(m, torch.tensor(C, dtype=torch.float32), torch.tensor(CY, dtype=torch.float32)).numpy()
            top = np.argsort(-l)[:nb]; Xb = C[top]
        else:
            pool = design_step(m, pool, rng, g, cond)
            Xb = pool[rng.choice(64, nb, replace=False)]
            fresh = rng.choice(64, 2, replace=False); pool[fresh] = boards(rng, 2, H, 'highlife')[0]
        X = np.concatenate([Xa, Xb]); Y = np.concatenate([Ya, ca_step(Xb, 'highlife')])
        loss = Fn.binary_cross_entropy_with_logits(m(torch.tensor(X, dtype=torch.float32)), torch.tensor(Y, dtype=torch.float32))
        opt.zero_grad(); loss.backward(); opt.step(); sch.step()
        if (it + 1) % 250 == 0:
            curve[it + 1] = probe(m, Xe, Ye, ne)
            P = (m(torch.tensor(Xe, dtype=torch.float32)) > 0).detach().numpy(); d7 = (Xe == 0) & (ne == 7)
            curve[it + 1]['born7'] = float(P[d7].mean()); comp[it + 1] = composition(pool if cond != 'mine' else Xb)
            print(it + 1, curve[it + 1], 'designed dead6/dead7 share', comp[it + 1][0][6], comp[it + 1][0][7], flush=True)
    return m, curve, comp


if __name__ == '__main__':
    cond, seed = sys.argv[1], int(sys.argv[2]); tagc = cond + ('_sched' if int(os.environ.get('SCHED', 0)) else ''); steps = int(os.environ.get('STEPS', 4000)); t0 = time.time()
    m, curve, comp = run(cond, seed, steps)
    r = evaluate(m, 'highlife'); r['big_err'], r['big_ok'] = transfer(m, 'highlife')
    soup_comp = composition(boards(np.random.default_rng(1), 512, H, 'highlife')[0])
    r.update(cond=tagc, seed=seed, steps=steps, secs=round(time.time() - t0), born6_final=r['table'][0][6], born7_final=r['table'][0][7],
             exact=bool(r['table'][0][6] >= 0.9 and r['board_ok'] >= 0.9), curve=curve, designed_composition=comp, soup_composition=soup_comp)
    os.makedirs('results/selfschool', exist_ok=True); torch.save(m.state_dict(), f'runs/selfschool_{tagc}_{seed}.pt')
    f = f'results/selfschool/{tagc}_{seed}.json'
    if os.path.exists(f): f = f.replace('.json', f'_{int(time.time())}.json')
    json.dump(r, open(f, 'w'), indent=1)
    print(json.dumps({k: r[k] for k in ('cond', 'seed', 'born6_final', 'born7_final', 'board_ok', 'cell_err', 'exact', 'secs')}), flush=True)

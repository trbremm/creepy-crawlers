"""Where does the first error happen under noise? For a machine (ARM, SEED) and a noise setting, run the soft counter until the first wrong
cell; record its distance from the exact head, which group was wrong (symbol / head), and what it became.
  ARM=b SEED=1 EPS=0.3 SIGMA=0 N=32 REPS=10 python where.py -> results/where_<arm>_s<seed>_e<eps>_g<sigma>_n<n>.json"""
import os, sys, json
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import tm
EPS, SIG, N, REPS, TICKS = float(os.environ.get('EPS', 0.3)), float(os.environ.get('SIGMA', 0)), int(os.environ.get('N', 32)), int(os.environ.get('REPS', 10)), 5000
net = tm.Vol(tm.SEED); net.load_state_dict(torch.load(f'{HERE}/runs/{tm.NAME}.pt')['state']); W = net.W(N + 4); out = []
names = ['0', '1', 'B'], ['-', 'C', 'R', 'H']
with torch.no_grad():
    for rep in range(REPS):
        torch.manual_seed(2000 + rep); sym, head = tm.counter_start(N); x = tm.code(sym, head); es, eh = sym, head
        for k in range(1, TICKS + 1):
            hpos = int(np.nonzero(eh[0])[0][0]); hst = int(eh[0, hpos]); es, eh = tm.tm_step(es, eh)
            x = (1 - EPS) * x + EPS * torch.cat([torch.distributions.Dirichlet(torch.ones(3)).sample(x.shape[:2]), torch.distributions.Dirichlet(torch.ones(4)).sample(x.shape[:2])], -1)
            lg = net.tick(tm.pad(x), W, tm.S0, noise=SIG)[0][:, 1:-1]; x = tm.soft(lg)
            vs, vh = lg[0, :, :3].argmax(-1).numpy(), lg[0, :, 3:].argmax(-1).numpy()
            bad = np.nonzero((vs != es[0]) | (vh != eh[0]))[0]
            if len(bad):
                c = int(bad[0]); r = dict(rep=rep, tick=k, cell=c, dist_from_head=c - hpos, head_state_before=names[1][hst],
                                         sym=f'{names[0][es[0, c]]}->{names[0][vs[c]]}', head=f'{names[1][eh[0, c]]}->{names[1][vh[c]]}', n_bad=len(bad))
                out.append(r); print(r, flush=True); break
        else:
            out.append(dict(rep=rep, tick=None)); print(rep, 'no error', flush=True)
json.dump(out, open(f'{HERE}/results/where_{tm.ARM}_s{tm.SEED}_e{EPS}_g{SIG}_n{N}.json', 'w'), indent=1)

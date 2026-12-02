"""Evaluate pooled rule nets: rule maps, collective stats over several starts (100 agents and 400 agents in a 2x wider world), export for the browser."""
import os, sys, json
os.environ.setdefault('H', '32'); os.environ.setdefault('POOL', 'multi')
import numpy as np, torch
import learn, sim

G = np.linspace(-7, 7, 57)


@torch.no_grad()
def maps(m):
    X, Y = np.meshgrid(G, G); n = X.size; out = {}
    for name, dth in [('same', 0.0), ('left', np.pi / 2)]:
        pos = np.zeros((n, 2, 2)); pos[:, 0] = 50; pos[:, 1, 0] = 50 + X.ravel(); pos[:, 1, 1] = 50 + Y.ravel()
        th = np.zeros((n, 2)); th[:, 1] = dth
        mu, _ = m(torch.tensor(pos, dtype=torch.float32), torch.tensor(th, dtype=torch.float32), 100.0)
        true = np.array([sim.desired_turn(pos[k], th[k], 100.0, noise=False)[0] for k in range(n)])
        out[name] = dict(net=np.degrees(mu[:, 0].numpy()).reshape(X.shape), true=np.degrees(true).reshape(X.shape))
    return out


def collective(m, n, Lw, starts=4, steps=300):
    S = {'net': [], 'true': []}
    for s in range(starts):
        P, TH = learn.run_alone(m, n, Lw, steps, 500 + s)
        S['net'].append(sim.stats(P, TH, Lw))
        Pt, THt, _ = sim.run(n, Lw, steps, np.random.default_rng(500 + s), burn=300)
        S['true'].append(sim.stats(Pt, THt, Lw))
    return {k: {q: [round(d[q], 3) for d in v] for q in ['pol', 'nnd', 'big']} for k, v in S.items()}


def export(m):
    sd = {k: v.numpy().tolist() for k, v in m.state_dict().items()}
    return sd


if __name__ == '__main__':
    res = {}
    for seed in [int(a) for a in sys.argv[1:]]:
        m = learn.Rule(); m.load_state_dict(torch.load(f'rule{os.environ.get("TAG", "m")}_{seed}.pt')); m.eval()
        res[seed] = dict(c100=collective(m, 100, 30.0), c400=collective(m, 400, 60.0))
        print(seed, json.dumps(res[seed]), flush=True)
        mp = maps(m); np.savez(f'maps{os.environ.get("TAG", "m")}_{seed}.npz', **{f'{k}_{q}': v[q] for k, v in mp.items() for q in v})
    json.dump(res, open(f'collective{os.environ.get("TAG", "m")}.json', 'w'))

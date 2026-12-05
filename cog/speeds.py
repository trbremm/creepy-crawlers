"""School 2b: one trained GRU run at clock speeds x1, x2, x4, x8 (see PREDICTIONS.md). Usage: python speeds.py SEED"""
import sys, json, numpy as np, torch, corr
torch.set_num_threads(1)
seed = int(sys.argv[1]); net = corr.GRU(); net.load_state_dict(torch.load(f'net_corr_gru_{seed}.pt')); net.eval()
SPEEDS, W, T = (1, 2, 4, 8), 60, 480
def view(x, s):   # the last W*s real steps, pooled s at a time (any event -> 1)
    v = x[:, -W * s:]; return v.reshape(v.shape[0], W, s, 3).max(2)
tests = {'delay 2-8': dict(dmin=2, dmax=8), 'delay 12-16': dict(dmin=12, dmax=16), 'delay 30-40': dict(dmin=30, dmax=40), 'delay 40-60': dict(dmin=40, dmax=60)}
rng = np.random.default_rng(4242); out = {'seed': seed}
with torch.no_grad():
    for name, kw in tests.items():
        x, y = corr.batch(rng, 2000, T=T, **kw); y = torch.tensor(y) > 0.5
        L = torch.stack([net(torch.tensor(view(x, s))) for s in SPEEDS])            # speeds x B
        each = {f'x{s}': round(float(((L[i] > 0) == y).float().mean()), 3) for i, s in enumerate(SPEEDS)}
        pick = L.abs().argmax(0); comb = L[pick, torch.arange(L.shape[1])]
        out[name] = dict(each, bank=round(float(((comb > 0) == y).float().mean()), 3), best_single=max(each.values()))
        print(name, out[name], flush=True)
json.dump(out, open(f'res_speeds_{seed}.json', 'w'))

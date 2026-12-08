"""Halt light: main's curved OR tree (ribbon/tree/treevol.py, TASK=or, trained apart, exact to 128 inputs in 3/3) joined to the imprecise
Turing machine (tm.py). Each tick, every tape cell's soft "halted" probability goes to one leaf of the tree (unused leaves get 0, i.e. off);
the root says "the machine has halted". Nothing is retrained. The join is plain wiring: read-out probability p -> leaf input 2p - 1, the
same +-1 code the tree was trained on with clean bits.
  ARM=c SEED=1 TREE_SEED=1 python halt.py   -> results/halt_<arm>_s<seed>_t<tree seed>.json
Records, per counter size n: the true halt tick, the first tick the root lights, false alarms (lit before the halt) and misses (dark after)."""
import os, sys, json, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import tm
ARM, SEED, TS = tm.ARM, tm.SEED, int(os.environ.get('TREE_SEED', '1')); TAG = os.environ.get('TAG', ''); SIGMA = float(os.environ.get('SIGMA', '0'))   # neuron noise in the machine while it runs


@torch.no_grad()
def trace(net, n, extra=200):
    """soft run of the counter; returns halted-probability per tick [ticks, n+2] and the true halt tick"""
    sym, head = tm.counter_start(n); T = n + 2; W = net.W(T + 2); x = tm.code(sym, head); es, eh = sym, head; P = []; halt = None; k = 0
    while True:
        k += 1; es, eh = tm.tm_step(es, eh)
        if halt is None and (eh == tm.HH).any(): halt = k
        lg = net.tick(tm.pad(x), W, tm.S0, noise=SIGMA)[0][:, 1:-1]; x = tm.soft(lg); P.append(x[0, :, 6].clone())
        if halt is not None and k >= halt + extra: break
        if k > 40000: break
    return torch.stack(P), halt


if __name__ == '__main__':
    net = tm.Vol(SEED); net.load_state_dict(torch.load(f'{HERE}/runs/tm_{ARM}_s{SEED}{TAG}.pt')['state'])
    torch.manual_seed(7); traces = {n: trace(net, n) for n in (4, 6, 8, 12)}
    os.environ.update(GEO='hyp', TASK='or', SEED=str(TS)); sys.path.insert(0, os.path.join(HERE, '..', 'ribbon', 'tree')); import treevol as TV
    tree = TV.Vol(TS); tree.load_state_dict(torch.load(os.path.join(HERE, '..', 'ribbon', 'tree', 'runs', f'tree_hyp_a0.7_s{TS}_or.pt'))['state'], strict=False)   # 'gop' (gate label) is unused by the OR task
    out = []
    for n, (P, halt) in traces.items():
        depth = max(3, math.ceil(math.log2(n + 2))); tr = TV.Tree(depth); S = 6 * depth
        bits = torch.zeros(len(P), 2 ** depth, dtype=torch.float64); bits[:, :n + 2] = P.double()
        with torch.no_grad(): root = tree.run(tr, bits, [S])[0][:, 0]
        lit = (root > 0).numpy(); k = np.arange(1, len(P) + 1); before, after = k < halt, k >= halt
        first = int(k[lit][0]) if lit.any() else None
        r = dict(n=n, depth=depth, halt_true=halt, first_lit=first, false_alarms=int(lit[before].sum()), ticks_before=int(before.sum()),
                 misses=int((~lit[after]).sum()), ticks_after=int(after.sum()), max_haltp_before=float(P[before.copy()].max()) if before.any() else None,
                 min_haltp_after=float(P[after.copy()].max(1).values.min()))
        out.append(r); print(f'halt {ARM} s{SEED} sigma {SIGMA} tree s{TS} n={n}: true {halt}, first lit {first}, false alarms {r["false_alarms"]}/{r["ticks_before"]}, '
                             f'misses {r["misses"]}/{r["ticks_after"]}, max halted-p before {r["max_haltp_before"]:.3g}, min after {r["min_haltp_after"]:.3f}', flush=True)
    json.dump(out, open(f'{HERE}/results/halt_{ARM}_s{SEED}_t{TS}{TAG}' + (f'_sig{SIGMA}' if SIGMA else '') + '.json', 'w'), indent=1)

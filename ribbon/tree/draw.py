"""Picture: the two tree volumes at depth 5 with one OR sum; node colour = right or wrong (seed 1)."""
import os, sys, json
import numpy as np, torch, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
os.environ['TASK'] = 'or'
fig, axs = plt.subplots(1, 2, figsize=(11, 5.6))
for ax, geo in zip(axs, ('hyp', 'flat')):
    os.environ['GEO'] = geo; os.environ['ALPHA'] = '0.7'; os.environ['SEED'] = '1'
    for m in [k for k in list(sys.modules) if k in ('treevol', 'geom')]: del sys.modules[m]
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import treevol as TV, geom as G
    net = TV.Vol(1); net.load_state_dict(torch.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'runs', '') + f'tree_{geo}_a0.7_s1_or.pt')['state']); tr = TV.Tree(5)
    rng = np.random.default_rng(3); bits = np.zeros((1, 32)); bits[0, rng.choice(32, 3, replace=False)] = 1; bits = torch.tensor(bits)
    with torch.no_grad(): p = (net.run(tr, bits, [30])[0][0] > 0).numpy(); y = TV.targets(tr, bits)[0].numpy()
    F, dep = G.frames(5, 0.7, 1.0, geo); c = G.place(F, geo, np.array([0j]))[:, 0]
    if geo == 'hyp': ax.add_patch(plt.Circle((0, 0), 1, fill=False, color='0.6', lw=0.8))
    P = G.place(F, geo, net.local().detach().numpy())
    ax.scatter(P.real.ravel(), P.imag.ravel(), s=2, c='0.75', zorder=1)
    for i in range(1, len(c)): j = (i - 1) // 2; ax.plot([c[i].real, c[j].real], [c[i].imag, c[j].imag], color='0.55', lw=0.6, zorder=2)
    col = ['#1D9E75' if p[i] == y[i] else '#D85A30' for i in range(len(c))]; mk = ['o' if y[i] else 's' for i in range(len(c))]
    for i in range(len(c)): ax.scatter([c[i].real], [c[i].imag], s=(28 if dep[i] < 5 else 14), c=col[i], marker=mk[i], zorder=3, edgecolors='k', linewidths=0.3)
    wrong = int((p != y).sum()); ax.set_aspect('equal'); ax.axis('off')
    ax.set_title(('Curved (hyperbolic) volume' if geo == 'hyp' else 'Flat volume') + f'\n32 leaves, 3 of them on: {wrong} of 63 nodes wrong', fontsize=11)
fig.text(0.5, 0.02, 'Tree volumes trained on 8 leaves, shown at 32. Green = the node answers right, coral = wrong; circle = something below it is on, square = nothing is.', ha='center', fontsize=9)
plt.tight_layout(rect=(0, 0.05, 1, 1)); plt.savefig(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'results', 'tree_or_depth5.png'), dpi=120); print('ok')

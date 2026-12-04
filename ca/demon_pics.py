"""Pictures and a 'what is the board made of' check for the entropy players.
Runs one 64x64 episode (300 rounds, soup seed 777) per player at HSTAR/ETA from env, saves the final boards side by side
(results/demon/boards_eta<ETA>.png) and a GIF per player, and measures the final board: density, h(2x2), share of live cells
that are frozen (same after 1 Life step) or period-2 (same after 2), and cells changed per Life step.
Usage: ETA=1.0 python demon_pics.py none thermo runs/demon_grad_0_h0.6_eta1.0.pt ..."""
import sys, os, json
import numpy as np, torch, imageio
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import demon
from ca import ca_step


def run(player, net, size=64, rounds=300, seed=777):
    rng = np.random.default_rng(seed); b = (rng.random((1, size, size)) < 0.35).astype(np.uint8)
    bank = np.zeros(1); frames = []
    for t in range(rounds):
        S0 = demon.h2np(b) * size * size; b = ca_step(b, 'life'); S1 = demon.h2np(b) * size * size
        bank += demon.ETA * (S0 - S1); k = np.floor(np.clip(bank, 0, size * size)).astype(int); bank -= k
        m = demon.choose(player, b, k, demon.h2np(b) - demon.HSTAR, bank, rng, net)
        if t % 3 == 0:  # frame: live cells white, cells the player just flipped red
            f = np.stack([b[0] * 255] * 3, -1).astype(np.uint8); f[m[0] == 1] = (230, 40, 40)
            frames.append(np.kron(f, np.ones((4, 4, 1), np.uint8)))
        b = b ^ m
    n1 = ca_step(b, 'life'); n2 = ca_step(n1, 'life'); live = b[0] == 1
    stats = dict(density=float(b.mean()), h2=float(demon.h2np(b)[0]),
                 frozen_live_share=float(((n1[0] == b[0]) & live).sum() / max(live.sum(), 1)),
                 period2_live_share=float(((n2[0] == b[0]) & live).sum() / max(live.sum(), 1)),
                 changed_per_step=float((n1 != b).mean()))
    return b[0], frames, stats


if __name__ == '__main__':
    out, tag = {}, f'eta{demon.ETA}'
    fig, ax = plt.subplots(1, len(sys.argv) - 1, figsize=(3.2 * (len(sys.argv) - 1), 3.6))
    for i, p in enumerate(sys.argv[1:]):
        if p.endswith('.pt'):
            net = demon.Player(); net.load_state_dict(torch.load(p)); name = 'vol_' + os.path.basename(p)[:-3]; player = 'vol'
        else: net, name, player = None, p, p
        b, frames, st = run(player, net); out[name] = st; print(name, st, flush=True)
        imageio.mimsave(f'results/demon/{name}_{tag}.gif', frames, duration=0.08, loop=0)
        ax[i].imshow(b, cmap='gray_r', interpolation='nearest'); ax[i].set_xticks([]); ax[i].set_yticks([])
        ax[i].set_title(f"{name.replace('vol_demon_grad_', 'vol ')}\nh={st['h2']:.2f} frozen={st['frozen_live_share']:.0%}", fontsize=8)
    plt.tight_layout(); plt.savefig(f'results/demon/boards_{tag}.png', dpi=130)
    json.dump(out, open(f'results/demon/boards_{tag}.json', 'w'), indent=1)

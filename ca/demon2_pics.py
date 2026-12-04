"""Final boards (64x64, round 300) for demon2 players on the disk and stripes maps; calm region tinted blue. Also a GIF per panel.
Usage: python demon2_pics.py thermo2 runs/demon2_1_hc0.3_hh0.75_eta1.0.pt"""
import sys, os, numpy as np, torch, imageio
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import demon2
players = sys.argv[1:]; fig, ax = plt.subplots(2, len(players), figsize=(3.4 * len(players), 7))
for j, p in enumerate(players):
    net, pl, name = None, p, p
    if p.endswith('.pt'): net = demon2.Player2(); net.load_state_dict(torch.load(p)); pl = 'vol'; name = 'vol seed ' + os.path.basename(p).split('_')[1]
    for i, mk in enumerate(['disk', 'stripes8']):
        res, frames, R = demon2.episode(pl, 1, 300, 777, mk, net, 64, keep=True)
        def img(b, m):
            f = np.where(R[..., None] == 0, np.array([205, 225, 255]), np.array([255, 255, 255])).astype(np.uint8)
            f[b == 1] = (20, 20, 20); f[m == 1] = (230, 40, 40); return np.kron(f, np.ones((4, 4, 1), np.uint8))
        ax[i, j].imshow(img(*frames[-1])); ax[i, j].set_xticks([]); ax[i, j].set_yticks([])
        ax[i, j].set_title(f"{name}, {mk}\ncalm h={res['h_calm']:.2f} (0.30), churn h={res['h_churn']:.2f} (0.75)", fontsize=8)
        imageio.mimsave(f"results/demon2/{name.replace(' ', '')}_{mk}.gif", [img(b, m) for b, m in frames], duration=0.08, loop=0)
plt.tight_layout(); plt.savefig('results/demon2/boards.png', dpi=120)

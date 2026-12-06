"""Picture of the volumes in this folder: learned point cloud (ribbon/wave runs) and the two spirals. -> results/geometry.png"""
import os, sys, json, math
import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
def cloud(name, T=4):
    g = json.load(open(f'{HERE}/results/{name}.json'))['geometry']; r, th, z = map(np.array, (g['r'], g['theta'], g['z']))
    return np.concatenate([np.stack([r * np.cos(th), r * np.sin(th), z + t], 1) for t in range(T)]), np.tile(np.arange(len(r)), T)
def spiral(turns, T=8, M=8, rad=0.6):
    out, col = [], []
    for s, n in enumerate(turns):
        z = np.arange(T * M) / M + 0.5 / M; th = 2 * math.pi * n * z * (1 if s == 0 else -1)
        out.append(np.stack([rad * np.cos(th), rad * np.sin(th), z], 1)); col += [s] * len(z)
    return np.concatenate(out), np.array(col)
fig = plt.figure(figsize=(16, 5))
panels = [('wave_L1_A1_s3', 'Free cloud, learned positions\n(wave task, loop, axis, seed 3): 4 slices'),
          ('ribbon_L1_A0_s2', 'Free cloud, learned positions\n(addition, loop, distance only, seed 2): 4 slices'),
          ((0.25, 0.25), 'Two spirals, same pitch\n(8 slices)'), ((0.25, 5 / 16), 'Two spirals, moiré pitch 4 vs 3.2\n(8 slices)')]
for i, (src, title) in enumerate(panels):
    ax = fig.add_subplot(1, 4, i + 1, projection='3d')
    if isinstance(src, str): P, c = cloud(src); cm = 'tab20'
    else: P, c = spiral(src); cm = 'coolwarm'
    ax.scatter(P[:, 2], P[:, 0], P[:, 1], c=c, cmap=cm, s=14, depthshade=False)
    ax.set_xlabel('axis (slices)'); ax.set_ylim(-1, 1); ax.set_zlim(-1, 1); ax.set_title(title, fontsize=9); ax.set_box_aspect((2, 1, 1))
plt.tight_layout(); plt.savefig(f'{HERE}/results/geometry.png', dpi=110); print('ok')

"""Export one memory episode of a trained volume for the viewer in docs/volume/ (owner, 2026-12-06: "I should have followed my early
instinct to have the volumes rendered for me to see").
  ARM=near python volview_export.py pat near 1 ''        -> docs/volume/scene_pat_near_1.js       (patmem run: real-valued pattern)
  python volview_export.py bits two 1                    -> docs/volume/scene_bits_two_1.js       (memvol run: on / off pattern, two offset lattices)
A scene holds: where every neuron sits, every link with its strength, and for every step of the episode what each neuron was shown,
its activity numbers, what it would answer if asked now, and how loud its neighbours were."""
import os, sys, json
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
kind, arm, seed = sys.argv[1], sys.argv[2], int(sys.argv[3]); tag = sys.argv[4] if len(sys.argv) > 4 else ''
from memschool import sched
rd = lambda a: np.round(np.asarray(a, dtype=float), 3).tolist()
torch.manual_seed(3); rng = np.random.default_rng(3)

if kind == 'pat':
    import patmem as P, memvol as M
    net = P.Vol(); net.load_state_dict(torch.load(f'{HERE}/runs/patmem_{arm}_{seed}{tag}.pt')['state']); W = M.geometry('square', np.random.default_rng(5))[0]
    pos = np.concatenate([P.XY, np.zeros((len(P.XY), 1))], 1); steps = sched(rng, 70, 1, 0, 0, False); comp = {k: P.fields(rng, 1) for k in set(steps) - {'.', 'R'}}
    pats = {k: v.sum(1) / np.sqrt(3) for k, v in comp.items()}; noise, K = P.NOISE, net.K
    title = dict(solo='Pattern memory: neurons that hear nobody', near='Pattern memory: neurons that hear by nearness', axes='Pattern memory: nearness plus the volume axes')[arm] + (f' ({tag[1:]})' if tag else '')
    note = 'Flat lattice of 96 neurons. The pattern is three waves laid over each other. Trained on gaps of 8 to 40 steps; this episode has a gap of 70 with one pattern shown that should be ignored.'
else:
    import memvol as M
    net = M.Vol(); net.load_state_dict(torch.load(f'{HERE}/runs/memvol_{arm}_{seed}{tag}.pt')['state']); W = M.geometry(arm, np.random.default_rng(782))[0]; n = 6
    xy = np.stack(np.meshgrid(np.arange(n), np.arange(n), indexing='ij'), -1).reshape(-1, 2).astype(float); pos = np.concatenate([xy, np.zeros((n * n, 1))], 1)
    if arm == 'two': q = pos.copy(); q[:, 0] += 0.35; q[:, 1] += 0.15; q[:, 2] = 0.7; pos = np.concatenate([pos, q], 0)
    steps = sched(rng, 40, 1, 0, 0, False); pats = {k: torch.tensor(rng.integers(0, 2, (1, len(pos))) * 2.0 - 1, dtype=torch.float32) for k in set(steps) - {'.', 'R'}}; noise, K = 0.05, 1
    title = 'On / off memory: two lattices laid over each other with an offset'; note = '72 neurons in two layers, wired by nearness only (the sheet wraps round at its edges; links across the wrap are not drawn). Each neuron keeps one on / off value.'

N = len(pos); CH = net.msg[0].in_features; h = torch.zeros(1, N, CH); z0 = torch.zeros(1, N, 1); frames = []
with torch.no_grad():
    for k in steps:
        x = pats[k][..., None] if k in pats else z0; heard = torch.einsum('kij,bjc->bikc', W, net.msg(h)).flatten(2) if K else torch.zeros(1, N, 0)
        inp = torch.cat([h, x, z0 + (k in 'AB'), z0 + (k == 'R'), heard] if K else [h, x, z0 + (k in 'AB'), z0 + (k == 'R')], 2)
        g = torch.sigmoid(net.gate(inp)); h = (1 - g) * h + g * torch.tanh(net.upd(inp)); h = h + noise * torch.randn_like(h)
        hr = torch.cat([h, z0, z0 + 0, z0 + 1, torch.zeros_like(heard)], 2) if False else None
        # "answer if asked now": run 4 recall steps from this state without touching the real state
        hh = h.clone()
        for _ in range(4):
            hd = torch.einsum('kij,bjc->bikc', W, net.msg(hh)).flatten(2) if K else None; ii = torch.cat([hh, z0, z0, z0 + 1] + ([hd] if K else []), 2)
            gg = torch.sigmoid(net.gate(ii)); hh = (1 - gg) * hh + gg * torch.tanh(net.upd(ii))
        frames.append(dict(kind=k[0], shown=rd(x[0, :, 0]), act=rd(h[0].T), answer=rd(net.out(hh)[0, :, 0]), heard=rd(heard[0].norm(dim=1) if K else torch.zeros(N))))
Wn = W[0].numpy(); d = pos[:, None] - pos[None]; links = [[int(i), int(j), round(float(Wn[i, j]), 3)] for i in range(N) for j in range(i + 1, N) if Wn[i, j] > 0.01 and np.abs(d[i, j]).max() < 2.5]
scene = dict(id=f'{kind}_{arm}_{seed}{tag}', title=title, note=note, bits=kind == 'bits', pos=rd(pos), links=links, target=rd(pats['A'][0]), frames=frames)
os.makedirs(f'{HERE}/../docs/volume', exist_ok=True)
open(f'{HERE}/../docs/volume/scene_{scene["id"]}.js', 'w').write('(window.SCENES = window.SCENES || []).push(' + json.dumps(scene, separators=(',', ':')) + ');\n')
print(scene['id'], N, 'neurons', len(links), 'links', len(frames), 'steps', ''.join(f['kind'] for f in frames))

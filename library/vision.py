"""Vision parts on the shelf (from the vision thread, branch claude/project-thread-z5v2gt, PR 36; its vision/seebug.py shows the wiring).
They are older-style ribbon parts (trained input gains and read-outs, bug/vol.Ribbon), so they sit on the shelf as kind 'module' with this
file as their runtime. The eye ring's output already crosses as a field-port arrow (read from the ommatidia's bearings, no trained read-out).
  bearing  one slice per ommatidium, closed into a ring, run mirror-paired (the ring and its mirror image, read-outs averaged); arrow out
  steer    the arrow (m_x, m_y) in -> steer line out (s > 0 = turn left)
  python library/vision.py import    -> copy bearing_s{1,2,3}_mir and steer_s{1,2,3} from the vision branch onto the shelf
Seer(bearing, steer, N) replaces eyes + seek in a composed bug: ring brightness -> bearing ring -> arrow -> steer, one tick per join."""
import os, sys, json, math, subprocess, io
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lib
BUG = os.path.join(HERE, '..', 'bug')
if BUG not in sys.path: sys.path.insert(0, BUG)
import vol as V, leg
BRANCH, SEE = 'origin/claude/project-thread-z5v2gt', 15.0


def ring_eyes(head, th, food, N):
    """as vision/seebug.py: N ommatidia round the head, brightness = max over food of (1 - d / SEE) exp(-dphi^2 / (2 acc^2))"""
    d = food - head; dist = np.hypot(d[:, 0], d[:, 1]); ang = np.arctan2(d[:, 1], d[:, 0]) - th; ph = 2 * np.pi * np.arange(N) / N; acc = 0.5 * 2 * np.pi / N
    dd = np.remainder(ph[None] - ang[:, None] + np.pi, 2 * np.pi) - np.pi
    return (np.clip(1 - dist / SEE, 0, None)[:, None] * np.exp(-dd ** 2 / (2 * acc ** 2))).max(0)


class Seer:
    def __init__(self, bearing, steer, N=12):
        p, q = lib.load(bearing), lib.load(steer); self.N = N; self.mi = (-torch.arange(N)) % N; self.ph = 2 * math.pi * torch.arange(N) / N
        self.eye = V.Ribbon([p], [0] * N, loop=True); self.eyem = V.Ribbon([p], [0] * N, loop=True); self.st = V.Ribbon([q], [0] * 2); self.m = torch.zeros(1, 2)

    @torch.no_grad()
    def step(self, b):
        x = torch.tensor(b, dtype=torch.float32)[None, :, None]
        o = 0.5 * (self.eye.step(x)[..., 0] + self.eyem.step(x[:, self.mi])[..., 0][:, self.mi])
        s = float(self.st.step(self.m[:, None].expand(1, 2, 2))[0, -1, 0])
        self.m = torch.stack([(o * torch.cos(self.ph)).sum(-1), (o * torch.sin(self.ph)).sum(-1)], -1) * (2.0 / self.N); return s


def import_vision():
    def fetch(path):
        return subprocess.run(['git', 'show', f'{BRANCH}:{path}'], capture_output=True, check=True, cwd=os.path.join(HERE, '..')).stdout
    for s in (1, 2, 3):
        for job, src, cin in (('bearing', f'bearing_s{s}_mir', 1), ('steer', f'steer_s{s}', 2)):
            net = leg.Part(s, cin, 1); net.load_state_dict(torch.load(io.BytesIO(fetch(f'vision/runs/{src}.pt')), map_location='cpu')['state'])
            res = json.loads(fetch(f'vision/results/{src}.json')); test = res.get('test', {})
            lib.save(f'{job}_s{s}', net.params(True), dict(kind='module', job=job, seed=s, version='from vision thread',
                     runtime='library/vision.py:Seer', volume='ribbon slice part with trained input gains and read-out (bug/vol.Ribbon), not a field-port cell',
                     port=dict(slots='ring of N slices, mirror-paired' if job == 'bearing' else '2 slices', fields=['brightness per ommatidium'] if job == 'bearing' else ['arrow (m_x, m_y)'],
                               outputs=['arrow over the ring (field-port arrow)'] if job == 'bearing' else ['steer']),
                     school=dict(script=f'vision/{job}.py', branch=BRANCH, steps=res.get('steps'), env='MIRROR=1' if job == 'bearing' else ''),
                     scores=test if job == 'steer' else {k: v for k, v in list(test.items())[:6]}, ready=True, bar='as judged by the vision thread (PR 36)'))
            print(f'{job}_s{s} shelved from {src}')


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'import': import_vision()

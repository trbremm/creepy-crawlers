"""The NORMALIZER cell (log 2026-12-09, thread "Recalibrate shelf parts without retraining"; owner "Do it" 09:41): an arrow in, the same
direction at unit length out, so a part downstream gets the unit arrow the port promises without a calibration from outside (the sleep
probe had to scale the fly's bearing eye by 1.17-1.52 because its arrow is 0.66-0.85 long).
Cell [F(a), P, P] on the field port (as the loom and number-to-angle cells). Output: slice 1's whole arrow = a / sqrt(|a|^2 + EPS^2), one tick
late (EPS 0.15: length .96-.99 for |a| .5-1, fading to 0 for no arrow at all; v1 had EPS 0.05).
Density rule: links averaged, density 0.5-3x per batch (after 300 steps at 1x), jitter 0.05.
  SEED=1 python fly/normcell.py   -> library/parts/norm_avg_s1.{pt,json}, fly/results/norm_s1.json
Inputs: fly/sumcell.arrows_seq with lengths 0-1.2 (held 3-30 ticks, half drifting), any direction."""
import os, sys, json, time, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sumcell as SU
DN, SC, PT, lib = SU.DN, SU.SC, SU.PT, SU.lib
SEED, STEPS = int(os.environ.get('SEED', '1')), int(os.environ.get('STEPS', '3000'))
LAY, MS, MS_TEST, BAR, AMAX = ['F', 'P', 'P'], SU.MS, SU.MS_TEST, 0.08, 1.2
EPS = float(os.environ.get('EPS', '0.15'))       # v1 0.05 (norm_e05_avg_s*): too sharp a knee at 0, RMSE .23-.29 (log 2026-12-09)
NAME = os.environ.get('NAME', 'norm_avg')


def teacher(a): return a / torch.sqrt((a ** 2).sum(-1, keepdim=True) + EPS ** 2)


def run(p, a, m=1.0, rng=None, noise=0.0):
    st = DN.DenseStrip([None, p, p], m, True, rng if rng is not None else np.random.default_rng(0)); h = st.zeros(a.shape[0]); out = []
    for t in range(a.shape[1]): h, ar = st.step(h, a[:, t][:, None], noise); out.append(ar[:, 1])
    return torch.stack(out, 1)


@torch.no_grad()
def test(p):
    rows = {}
    for m in MS_TEST:
        e, L, ang = [], [], []
        for dr in range(2):
            rng = np.random.default_rng(1000 * dr + int(10 * m) + 7); a = SU.arrows_seq(128, 300, rng, AMAX)
            o = run(p, a, m, rng)[:, 10:]; y = SU.late(teacher(a))[:, 10:]; e.append(float(torch.sqrt(((o - y) ** 2).sum(-1).mean())))
            big = SU.late(a)[:, 10:].norm(dim=-1) > 0.2
            L.append(float(o.norm(dim=-1)[big].mean()))
            d = torch.atan2(o[..., 1], o[..., 0]) - torch.atan2(y[..., 1], y[..., 0]); ang.append(float(torch.rad2deg(torch.atan2(torch.sin(d), torch.cos(d))[big].abs().median())))
        rows[f'm{m:g}'] = dict(rmse=round(float(np.mean(e)), 4), len_over_0p2=round(float(np.mean(L)), 3), angle_med_deg=round(float(np.mean(ang)), 2))
    return rows


def main():
    torch.manual_seed(SEED); rng = np.random.default_rng(SEED + 202); net = SC.Part(SEED)
    opt = torch.optim.Adam(net.parameters(), lr=0.01); sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, STEPS, 1e-3); hist = []; t0 = time.time()
    for step in range(1, STEPS + 1):
        m = 1.0 if step <= 300 else float(rng.choice(MS))
        a = SU.arrows_seq(32, 80, rng, AMAX); y = SU.late(teacher(a))
        o = run(net.part(), a, m, rng, PT.NOISE); loss = ((o - y)[:, 3:] ** 2).sum(-1).mean()
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step(); sched.step()
        if step % 250 == 0 or step == 1:
            hist.append(dict(step=step, m=m, loss=round(loss.item(), 5))); print(f'norm s{SEED} step {step} m {m} loss {loss.item():.4f} {time.time() - t0:.0f}s', flush=True)
    p = net.part(True); sc = test(p); print(f'norm s{SEED} test {sc}', flush=True)
    ready = all(v['rmse'] <= BAR for k, v in sc.items() if k != 'm0.5')
    meta = dict(kind='cell', job='norm', seed=SEED, rule='averaged links (divided by density), schooled at density 0.5-3x with jitter 0.05',
                runtime='library/density.py DenseStrip(norm=True) (= port.Strip at m = 1)',
                port=dict(slots=LAY, out_slices=[1], out_code='whole arrow', fields=['arrow a'], outputs=['a / sqrt(|a|^2 + 0.05^2): unit arrow, same direction']),
                school=dict(script='fly/normcell.py', env=dict(SEED=SEED), steps=STEPS, teacher=f'a / sqrt(|a|^2 + {EPS}^2), one tick late; |a| <= {AMAX}'),
                scores=sc, ready=ready, bar=f'RMSE <= {BAR} at 1x-3x', minutes=round((time.time() - t0) / 60, 1), log='log/2026-12-09 normalizer (design)')
    lib.save(f'{NAME}_s{SEED}', p, meta); json.dump(dict(hist=hist, **meta), open(f'{HERE}/results/{NAME}_s{SEED}.json', 'w'), indent=1)
    print(f'{NAME}_s{SEED}: ready {ready} ({meta["minutes"]} min)', flush=True)


if __name__ == '__main__':
    main()

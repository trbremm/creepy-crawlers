"""The RANGE school of the grasshopper (log 2026-12-09 00:16). A cell [F(D, 0), P, P] whose slice-1 arrow x is the range code
c = (d - 6 m) / 5 m of a leaf at d = 2-10 m, from the rectified parallax D that the frozen peering chain gives (hopper/peer.py: shelf eye
chi_mirpair_s<EYE>, relay_avg_s3 as a delay line, arrow adder sum_avg_s1 with a half-turn seam, sway-locked seam). The inputs are what the
board gives: scenes rendered for that eye, run through the frozen parts at upstream density 1 and 2, cached. Range part seed k stands on
eye seed k (as the medulla stands on its lamina).
Density rule (owner 12-08): links averaged, each batch at a new density m in 0.5-3 (copies jittered 0.05); 300 steps at 1x first.
Loss: every tick from WARM on (a range that holds through the sway), target one tick late.
  SEED=1 python hopper/range_school.py   (SWAY=ring TAG=_ring: schooled on the ring sway, hopper/peer.py RingSway)
  SEED=1 python hopper/range_school.py   -> library/parts/range_avg_s1.{pt,json}, hopper/results/range_s1.json"""
import os, sys, json, time
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import peer as P
sys.path.insert(0, os.path.join(HERE, '..', 'library'))
import school as SC, density as DN, port as PT, lib
torch.set_num_threads(int(os.environ.get('THREADS', '1')))
SEED, STEPS = int(os.environ.get('SEED', '1')), int(os.environ.get('STEPS', '3000')); EYE = int(os.environ.get('EYE', str(SEED)))
LAY, OUT, MS, MS_TEST = ['F', 'P', 'P'], 1, [0.5, 0.75, 1.0, 2.0, 3.0], [0.5, 1.0, 2.0, 3.0]
BATCH, TAG = int(os.environ.get('BATCH', '64')), os.environ.get('TAG', '')
PRE = (20, 200) if int(os.environ.get('PRE', '1')) else (0, 0)    # eye ticks of settling before the sway (the board's face phase)
T, WARM, NB, BAR_MED, BAR_P90 = 60, int(os.environ.get('WARM', '36')), int(os.environ.get('NB', '2048')), 0.6, 1.5
os.makedirs(f'{HERE}/results', exist_ok=True); os.makedirs(f'{HERE}/cache', exist_ok=True)


def data(m_up, n, seed_tag, off=0.1):
    fn = f'{HERE}/cache/D_eye{EYE}_m{m_up:g}_{seed_tag}_{n}_pre{PRE[1]}{"_ring" if P.SWAY == "ring" else ""}.pt'
    if os.path.exists(fn): return torch.load(fn)
    rng = np.random.default_rng([EYE, int(10 * m_up), 1 if seed_tag == 'train' else 2]); xs, ds, Ds = [], [], []
    for k in range(0, n, 256):
        pre = int(rng.integers(PRE[0], PRE[1] + 1)); lat, seams = None, None
        if P.SWAY == 'ring': u, seams = P.RingSway(256, m_up, rng).trace(T); lat = P.ring_lat(u, T * P.SUBP)      # SWAY=ring: the body's own ring sway
        x, d = P.scenes(256, rng, T, off=off, pre=pre, lat_eye=lat); Ds.append(P.parallax(EYE, torch.tensor(x), m_up, rng, pre=pre, seams=seams)); ds.append(torch.tensor(d, dtype=torch.float32))
    out = (torch.cat(Ds, 1).T.contiguous(), torch.cat(ds)); torch.save(out, fn); return out          # D [n, T], d [n]


def run(p, D, m=1.0, rng=None, noise=0.0):
    st = DN.DenseStrip([None if s == 'F' else p for s in LAY], m, True, rng if rng is not None else np.random.default_rng(0)); h = st.zeros(D.shape[0]); out = []
    for t in range(D.shape[1]):
        f = torch.stack([D[:, t], torch.zeros_like(D[:, t])], 1)[:, None]; h, ar = st.step(h, f, noise); out.append(ar[:, OUT, 0])
    return torch.stack(out, 1)


@torch.no_grad()
def test(p, sets):
    rows = {}
    for (m_up, D, d) in sets:
        for m in MS_TEST:
            mm = m if m_up != 'same' else m
            o = run(p, D, m, np.random.default_rng(int(10 * m) + 7)).numpy(); est = P.uncode(o); dd = d.numpy()
            e_last = np.abs(est[:, -1] - dd); e_mean = np.abs(est[:, -6:].mean(1) - dd)
            rows[f'up{m_up}_m{m:g}'] = dict(med_last=round(float(np.median(e_last)), 3), p90_last=round(float(np.percentile(e_last, 90)), 3),
                                          med_mean6=round(float(np.median(e_mean)), 3), p90_mean6=round(float(np.percentile(e_mean, 90)), 3))
    return rows


def main():
    t0 = time.time(); train = [data(1.0, NB, 'train'), data(2.0, NB, 'train'), data(3.0, NB, 'train')]; print(f'range s{SEED} eye {EYE}: data {time.time() - t0:.0f}s', flush=True)
    torch.manual_seed(SEED); rng = np.random.default_rng(SEED + 202); net = SC.Part(SEED + 300)
    opt = torch.optim.Adam(net.parameters(), lr=0.01); sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, STEPS, 1e-3); hist = []
    for step in range(1, STEPS + 1):
        m = 1.0 if step <= 300 else float(rng.choice(MS)); D, d = train[int(rng.integers(len(train)))]; idx = torch.tensor(rng.integers(0, D.shape[0], BATCH))
        Db, y = D[idx], torch.tensor(P.code(d[idx].numpy()), dtype=torch.float32)
        o = run(net.part(), Db, m, rng, PT.NOISE); loss = ((o[:, WARM + 1:] - y[:, None]) ** 2).mean()
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step(); sched.step()
        if step % 250 == 0 or step == 1:
            hist.append(dict(step=step, m=m, loss=round(loss.item(), 5))); print(f'range s{SEED} step {step} m {m} loss {loss.item():.4f} ({5 * loss.item() ** 0.5:.2f} m rms) {time.time() - t0:.0f}s', flush=True)
    p = net.part(True)
    sets = [(1.0, *data(1.0, 1024, 'test')), (2.0, *data(2.0, 1024, 'test')), (3.0, *data(3.0, 1024, 'test')), (0.5, *data(0.5, 1024, 'test'))]
    sc = test(p, sets); print(f'range s{SEED} test {json.dumps(sc)}', flush=True)
    ready = all(v['med_mean6'] <= BAR_MED and v['p90_mean6'] <= BAR_P90 for k, v in sc.items() if 'up0.5' not in k and not k.endswith('m0.5'))
    meta = dict(kind='cell', job='range', seed=SEED, eye=f'chi_mirpair_s{EYE}', rule='averaged links (divided by density), schooled at density 0.5-3x with jitter 0.05 (300 steps at 1x first)',
                runtime='library/density.py DenseStrip(norm=True)',
                port=dict(slots=LAY, out_slices=[OUT], out_code='dip (arrow x)', fields=['rectified parallax (D, 0) from hopper/peer.py'], outputs=['range code c = (d - 6 m) / 5 m']),
                stands_on=dict(sway=P.SWAY if P.SWAY == 'sine' else dict(kind='ring', part=P.RING_PART, n=P.NRING, kseam=P.KSEAM, gsw=P.GSW, norm=P.NORM), eye=f'chi_mirpair_s{EYE} (N {P.N})', delay=f'{P.DELAY_PART} x {P.NDELAY}', diff=P.DIFF_PART, GY=P.GY, SEAMLAG=P.SEAMLAG, sine=dict(period_brain_ticks=P.PB, subp=P.SUBP, amp_m=P.AMP)),
                school=dict(script='hopper/range_school.py', env=dict(SEED=SEED, EYE=EYE, STEPS=STEPS, BATCH=BATCH, TAG=TAG), steps=STEPS, teacher='range code of the true distance, every tick after WARM (one tick late is the same constant)', warm=WARM, pre_eye_ticks=PRE,
                            scenes='leaf 2-10 m, bearing offset +-0.1 rad, eye settled 20-200 ticks on the still scene first, sway +-0.6 m, period 1.44 s; upstream parts at density 1, 2 and 3'),
                scores=sc, ready=ready, bar=f'median |range error| <= {BAR_MED} m and 90th percentile <= {BAR_P90} m (mean of the last 6 ticks) at 1x-3x, upstream 1x-3x',
                minutes=round((time.time() - t0) / 60, 1), log='log/2026-12-09/0016 (design)')
    lib.save(f'range_avg{TAG}_s{SEED}', p, meta); json.dump(dict(hist=hist, **meta), open(f'{HERE}/results/range{TAG}_s{SEED}.json', 'w'), indent=1)
    print(f'range_avg{TAG}_s{SEED}: ready {ready} ({meta["minutes"]} min)', flush=True)


if __name__ == '__main__':
    main()

"""Schools for FIELD PARTS (library/fieldpart.py; log 2026-12-09 "Crack the low-density scaling problem"). The same jobs, teachers and
losses as the shelf schools (relay: library/school.py; arrow adder: fly/sumcell.py), but the part is a field sampled afresh every batch at a
density m drawn from MS (default 0.5, 0.75, 1, 2, 3), field slices at even angles, links averaged, jitter 0.05.
  JOB=relay|sum|oppose SEED=1 [SHEETS=1 H=3 STEPS=..] python library/field_school.py -> library/parts/f<job>_<tag>_s<seed>.{pt,json}
Test (fieldtest): the job's test at m = 0.25, 0.5, 0.75, 1, 2, 3, 3 fresh clouds each; old shelf parts can be run through the same test."""
import os, sys, json, time
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
for p in (os.path.join(HERE, '..', 'bug'), os.path.join(HERE, '..', 'fly')):
    if p not in sys.path: sys.path.insert(0, p)
torch.set_num_threads(int(os.environ.get('THREADS', '1')))
import port as PT, fieldpart as FP, lib
JOB, SEED = os.environ.get('JOB', 'relay'), int(os.environ.get('SEED', '1'))
MS = [float(v) for v in os.environ.get('MS', '0.5,0.75,1,2,3').split(',')]; MS_TEST = [0.25, 0.5, 0.75, 1.0, 2.0, 3.0]
FREE = int(os.environ.get('FREE', '0'))       # control: the old 16 free points (school.Part) in the same school (even field slices, random keep at m < 1)
TAG = os.environ.get('TAG', 'free' if FREE else f"L{os.environ.get('SHEETS', '1')}H{os.environ.get('H', '3')}")


def sum_run(p, a, b, m, rng, sign=1.0, noise=0.0):
    FP.use(m, rng); st = PT.Strip([None, p, None]); h = st.zeros(a.shape[0]); out = []
    for t in range(a.shape[1]):
        h, ar = st.step(h, torch.stack([a[:, t], sign * b[:, t]], 1), noise); out.append(ar[:, 1])
    return torch.stack(out, 1)


@torch.no_grad()
def fieldtest(job, p, draws=3):
    import school as SC
    rows = {}
    for m in MS_TEST:
        acc = []
        for dr in range(draws):
            sd = 7000 + 100 * dr + int(10 * m)
            if job == 'relay':
                r = {}
                for k, pc, s in (('12', [12], 912), ('24', [24], 924), ('j4_24', [4] * 6, 974)):
                    FP.use(m, np.random.default_rng(sd)); q = SC.relay_score(p, pc, np.random.default_rng(s)); r[f'followed_{k}'] = q['followed']; r[f'rmse_{k}'] = q['rmse_median']
            elif job == 'wave':
                r = {}
                for k in ('alone_12', 'alone_24', 'ports_every6_24'):
                    FP.use(m, np.random.default_rng(sd)); q = SC.wave_score(p, 'body', *SC.WAVE_TESTS[k]); r[f'followed_{k}'] = q['followed']; r[f'rmse_{k}'] = q['rmse_median']
            elif job == 'seek':
                import seek as SK
                SK.DARK = 0.5; x = SK.eyes_seq(256, 400, np.random.default_rng(999)); y = SK.teacher(x[..., 0], x[..., 1])
                FP.use(m, np.random.default_rng(sd)); out = SC.cell_run(p, ['F', 'P', 'P'], [1], x[:, :, None])[..., 0]; yl = torch.cat([y[:, :1], y[:, :-1]], 1)
                r = dict(rmse_late1=float(torch.sqrt(((out[:, 5:] - yl[:, 5:]) ** 2).mean())))
            elif job in ('sum', 'oppose'):
                import sumcell as SU
                r = {}
                rng = np.random.default_rng(sd + 9); a = SU.arrows_seq(128, 300, rng); b = -a + SU.arrows_seq(128, 300, rng, amax=0.06)
                o = sum_run(p, a, b, m, rng, 1.0); y = SU.late(a + b)
                r['rmse_cancel'] = float(torch.sqrt(((o - y)[:, 10:] ** 2).sum(-1).mean()))
                for sign in (1.0, -1.0):
                    rng = np.random.default_rng(sd + (5 if sign < 0 else 0)); a, b = SU.arrows_seq(128, 300, rng), SU.arrows_seq(128, 300, rng)
                    o = sum_run(p, a, b, m, rng, sign); y = SU.late(a + sign * b)
                    r['rmse_' + ('sum' if sign > 0 else 'diff')] = float(torch.sqrt(((o - y)[:, 10:] ** 2).sum(-1).mean()))
            acc.append(r)
        rows[f'm{m:g}'] = {k: round(float(np.mean([a[k] for a in acc])), 4) for k in acc[0]}
    FP.plain(); return rows


def P(net): return net.part() if FREE else net


def school(net, rng, steps):
    import school as SC
    opt = torch.optim.Adam(net.parameters(), lr=0.01); sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, steps, 1e-3); hist = []; t0 = time.time()
    for step in range(1, steps + 1):
        m = 1.0 if step <= 300 else float(rng.choice(MS))
        if JOB == 'relay':
            from cord import line
            NSEG = 12; k = int(rng.integers(0, 4)); cuts = sorted(rng.choice(np.arange(1, NSEG), k, replace=False).tolist()) if k else []
            kinds = SC.chain_kinds(np.diff([0] + cuts + [NSEG]).tolist()); T = len(kinds) + SC.WARM + 60; x = line(32, T, rng)
            Y, mk = SC.chain_design(x, kinds); FP.use(m, rng); out = SC.chain_run(P(net), kinds, x, PT.NOISE); di = [i for i, kk in enumerate(kinds) if kk == 'P']
            loss = (((out - Y) ** 2) * mk[None])[:, :, di].sum() / (mk[:, di].sum() * 32)
        else:
            import sumcell as SU
            sign = float(rng.choice([1.0, -1.0])); a, b = SU.arrows_seq(32, 80, rng), SU.arrows_seq(32, 80, rng)
            if JOB == 'oppose' and rng.random() < 0.5:   # near-cancelling pulls: b = -sign a + a small arrow (balance feedback, log 2026-12-12)
                b = -sign * a + SU.arrows_seq(32, 80, rng, amax=0.06)
            y = SU.late(a + sign * b)
            o = sum_run(P(net), a, b, m, rng, sign, PT.NOISE); loss = ((o - y)[:, 3:] ** 2).sum(-1).mean()
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(net.parameters(), 1.0); opt.step(); sched.step()
        if step % 250 == 0 or step == 1:
            hist.append(dict(step=step, m=m, loss=round(loss.item(), 5))); print(f'f{JOB} {TAG} s{SEED} step {step} m {m} loss {loss.item():.4f} {time.time() - t0:.0f}s', flush=True)
    FP.plain(); return hist


def main():
    if len(sys.argv) > 1 and sys.argv[1] == 'test':                       # python library/field_school.py test <job> <part> ...: old or field parts
        job = sys.argv[2]; os.makedirs(f'{HERE}/results/fieldpart', exist_ok=True)
        for name in sys.argv[3:]:
            p = FP.load(name) if lib.meta(name).get('field') else lib.load(name); r = fieldtest(job, p)
            json.dump(dict(part=name, job=job, rows=r), open(f'{HERE}/results/fieldpart/test_{name}.json', 'w'), indent=1); print(name, json.dumps(r), flush=True)
        return
    steps = int(os.environ.get('STEPS', '4000' if JOB == 'relay' else '3000'))
    torch.manual_seed(SEED); rng = np.random.default_rng(SEED + 101); t0 = time.time()
    import school as SC
    net = SC.Part(SEED) if FREE else FP.FieldPart(SEED)
    hist = school(net, rng, steps); net.requires_grad_(False); sc = fieldtest(JOB, P(net) if not FREE else net.part(True)); print(f'f{JOB} {TAG} s{SEED} test {json.dumps(sc)}', flush=True)
    name = f'f{JOB}_{TAG}_s{SEED}'
    if FREE:
        lib.save(name, net.part(True), dict(kind='chain' if JOB == 'relay' else 'cell', job=JOB, seed=SEED, ready=False, control='16 free points in the field school (even field slices)', scores=sc))
        json.dump(dict(hist=hist, scores=sc), open(f'{HERE}/results/fieldpart/{name}.json', 'w'), indent=1); print('saved', name, flush=True); return
    FP.save(name, net, dict(kind='chain' if JOB == 'relay' else 'cell', job=JOB, seed=SEED, field=True, sheets=net.L, H=net.H, ready=False,
            port=lib.CHAIN_PORT if JOB == 'relay' else dict(slots=['F', 'P', 'F'], out_slices=[1], out_code='whole arrow'),
            school=dict(script='library/field_school.py', env=dict(JOB=JOB, SEED=SEED, SHEETS=net.L, H=net.H, MS=MS), steps=steps),
            scores=sc, minutes=round((time.time() - t0) / 60, 1), log='log/2026-12-09 low density'))
    json.dump(dict(hist=hist, scores=sc), open(f'{HERE}/results/fieldpart/{name}.json', 'w'), indent=1); print('saved', name, flush=True)


if __name__ == '__main__':
    os.makedirs(f'{HERE}/results/fieldpart', exist_ok=True); main()

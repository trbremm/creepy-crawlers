"""Old shelf parts against their averaged retrains (LOG 2026-12-08 16:11): each part on its own job's test, at its trained density and at
other densities (library/density.DenseStrip: m copies per point jittered 0.05, or a random share for m < 1).
  python library/avg_eval.py <part> [<part> ...]   -> library/results/avg_eval/<part>.json
Fresh clouds (log 2026-12-12, density audit): SEEDBASE=<int> (default 4242) moves every cloud draw, OUT=<folder> (default avg_eval)
writes library/results/<OUT>/<part>.json. ½x now uses even field rings (density.EVEN_FIELD=1, the default since log 2026-12-09).
Settings: m1 (exact, plain port.Strip), m1j (jitter 0.05), m0.5, m2, m3; 'avg' = links divided by m; old parts also 'sum' (as trained).
At m = 1 exact both rules are the same. One jitter draw per setting (rng fixed per setting, the same for every part)."""
import os, sys, json, time
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import port as PT, lib, density as DN
import school as SC
DN.KEEP_HEAR = False; _Plain = PT.Strip
SETTINGS = [('m1', 1.0, 0), ('m1j', 1.0, 1), ('m0.5', 0.5, 0), ('m2', 2.0, 0), ('m3', 3.0, 0)]


def use(m, jit, rule, seed, field=False):
    DN.JIT1 = jit; rng = np.random.default_rng(seed)
    if field:   # field part (library/fieldpart.py): a fresh even sample at density m, jittered 0.05 (m1 exact = sigma 0)
        import fieldpart as FP; FP.use(m, rng, 0.0 if (m == 1 and not jit) else None); return
    PT.Strip = _Plain if (m == 1 and not jit) else (lambda slots, loop=False: DN.DenseStrip(slots, m, rule == 'avg', rng))


@torch.no_grad()
def test(name):
    meta = lib.meta(name); job = meta['job']
    if meta.get('field'):
        import fieldpart as FP; p = FP.load(name)
    else: p = lib.load(name); ver = meta.get('version', '') or ''
    if job == 'relay':
        return {f'followed_{k}': SC.relay_score(p, pc, np.random.default_rng(sd))['followed'] for k, pc, sd in (('12', [12], 912), ('24', [24], 924), ('j4_24', [4] * 6, 974))}
    if job in ('body', 'invert'):
        return {f'followed_{k}': SC.wave_score(p, job, *SC.WAVE_TESTS[k])['followed'] for k in ('alone_12', 'alone_24', 'ports_every6_24')}
    lay, outs = meta['port']['slots'], meta['port']['out_slices']
    if job == 'seek':
        import seek as SK
        SK.DARK = 0.5; x = SK.eyes_seq(256, 400, np.random.default_rng(999)); y = SK.teacher(x[..., 0], x[..., 1])
        out = SC.cell_run(p, lay, outs, x[:, :, None])[..., 0]; yl = torch.cat([y[:, :1], y[:, :-1]], 1)
        return dict(rmse_late1=float(torch.sqrt(((out[:, 5:] - yl[:, 5:]) ** 2).mean())))
    if job == 'antenna':
        s, f = SC.antenna_seq(256, 400, np.random.default_rng(999)); y = SC.antenna_teacher(s, f[..., 0], f[..., 1])
        out = SC.cell_run(p, lay, outs, torch.stack([torch.stack([s, torch.zeros_like(s)], -1), f], 2))[..., 0]; yl = torch.cat([y[:, :1], y[:, :-1]], 1)
        return dict(rmse_late1=float(torch.sqrt(((out[:, 3:] - yl[:, 3:]) ** 2).mean())))
    if job == 'mult':
        a, b = SC.mult_seq(256, 400, np.random.default_rng(999)); z = torch.zeros_like(a)
        out = SC.cell_run(p, lay, outs, torch.stack([torch.stack([a, z], -1), torch.stack([b, z], -1)], 2))[..., 0]; y = a * b
        return dict(rmse_late1=float(torch.sqrt(((out[:, 10:] - y[:, 9:399]) ** 2).mean())))
    if job == 'nangle':
        b = SC.nangle_seq(256, 400, np.random.default_rng(999)); out = SC.nangle_run(p, b, lay); yb = torch.cat([b[:, :1], b[:, :-1]], 1)
        return dict(cos_rmse=float(torch.sqrt(((torch.cos(torch.atan2(out[..., 1], out[..., 0])) - yb) ** 2)[:, 10:].mean())))
    if job == 'angle':
        from cord import line
        s = line(256, 400, np.random.default_rng(999)); st = PT.Strip([None if c == 'F' else p for c in lay]); h = st.zeros(256); out = []
        for t in range(400): h, ar = st.step(h, torch.stack([s[:, t], torch.zeros_like(s[:, t])], -1)[:, None]); out.append(ar[:, 1])
        out = torch.stack(out, 1); g = SC.gain(s).clamp(-1, 1); gl = torch.cat([g[:, :1], g[:, :-1]], 1)
        return dict(gain_rmse=float(torch.sqrt(((torch.cos(torch.atan2(out[..., 1], out[..., 0])) - gl) ** 2)[:, 10:].mean())))
    if job == 'leg':
        r = {}
        for q in ('+0.0', '+0.5', '-0.5'):
            w = SC.leg_walk(p, 4, 16, float(q)); tw = SC.leg_walk(p, 4, 16, float(q), teach=True)
            r[q] = (w, tw)
        return dict(walk_ratio=r['+0.0'][0]['dist'] / max(1e-6, r['+0.0'][1]['dist']),
                    turn_ratio=min(abs(r[q][0]['heading']) / abs(r[q][1]['heading']) for q in ('+0.5', '-0.5')))
    raise ValueError(job)


def main():
    out_dir = f"{HERE}/results/{os.environ.get('OUT', 'avg_eval')}"; base = int(os.environ.get('SEEDBASE', '4242'))
    os.makedirs(out_dir, exist_ok=True)
    for name in sys.argv[1:]:
        t0 = time.time(); field = bool(lib.meta(name).get('field')); avg = '_avg' in name or 'dens_norm' in name or field; res = dict(part=name, settings={})
        for key, m, jit in SETTINGS:
            for rule in (('avg',) if (avg or m == 1) else ('sum', 'avg')):
                use(m, jit, rule, base + int(10 * m) + jit, field); res['settings'][f'{key}_{rule}'] = test(name)
        PT.Strip = _Plain; DN.JIT1 = 0; res['secs'] = round(time.time() - t0); res['seedbase'] = base; res['even_field'] = DN.EVEN_FIELD
        json.dump(res, open(f'{out_dir}/{name}.json', 'w'), indent=1); print(name, json.dumps(res['settings']), flush=True)


if __name__ == '__main__':
    main()

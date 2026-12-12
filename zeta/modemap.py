"""Mode maps of loop boards (log 2026-12-12 21:47). Every eigenvalue of the one-tick linearized map J in the complex plane:
|lambda| = grows or fades per tick, angle = flicker rate. Nothing trained.
  JOB=dial   python zeta/modemap.py  -> zeta/results/modemap_dial.json   (M1: features of the dial's ½x-3x rings; uses zeta/loopzeta.py)
  JOB=relay  python zeta/modemap.py  -> zeta/results/modemap_relay.json  (M2: travelling pulse on open relay strips vs linear transfer)
  JOB=relayx python zeta/modemap.py  -> zeta/results/modemap_relayx.json (M2 on the carried arrow x)
  JOB=perp   python zeta/modemap.py  -> adds mode perpendicularity to modemap_dial.json
  JOB=maps   python zeta/modemap.py  -> docs/zeta/modes.json             (eigenvalues for the page: a few dial rings and relay strips)
Env: PARTS, MS, SEEDS, SEEDS_HI as in loopzeta.py"""
import os, sys, json, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
for p in (HERE, os.path.join(ROOT, 'decide'), os.path.join(ROOT, 'library'), os.path.join(ROOT, 'bug')):
    if p not in sys.path: sys.path.insert(0, p)
os.environ.setdefault('NB', '0')
import loopzeta as LZ, density as DN, lib, energy as E
from scipy.stats import spearmanr

def _rng(s):
    a, b = (s.split('-') + [None])[:2]; return list(range(int(a), int(b) + 1)) if b else [int(x) for x in s.split(',')]
MS = [float(x) for x in os.environ.get('MS', '0.5,1,2,3').split(',')]


def profile(ev, K=96):
    """sorted |lambda| resampled to K values (comparable across densities)"""
    a = np.sort(np.abs(ev))[::-1]; return np.interp(np.linspace(0, 1, K), np.linspace(0, 1, len(a)), a)


def transient(J, T=12):
    M, best = np.eye(len(J)), 0.0
    for _ in range(T): M = J @ M; best = max(best, float(np.linalg.norm(M, 2)))
    return best


def dial_features(part, m, seed):
    d, Js = LZ.jacobians(part, m, seed)
    F1, F2, F3, P = [], [], [], []
    for J in Js:
        ev = np.linalg.eigvals(J)
        F1.append(int(((np.abs(ev) > .8) & (np.abs(np.angle(ev)) < .3)).sum()))
        F2.append(float(np.abs(ev[ev.real < 0]).sum())); P.append(profile(ev))
    F3 = [transient(J) for J in Js[::6]]
    return dict(part=part, m=m, seed=seed, F1_hold=float(np.median(F1)), F2_flick=float(np.median(F2)), F3_amp=float(np.median(F3)),
                prof=np.mean(P, 0).tolist())


def job_dial():
    parts = os.environ.get('PARTS', 'twoway_s1,twoway_s2,twoway_s3').split(',')
    old = {(r['part'], r['m'], r['seed']): r for f in os.listdir(os.path.join(HERE, 'results')) if f.startswith('loopzeta_twoway')
           for r in json.load(open(os.path.join(HERE, 'results', f)))}
    rows = []
    for part in parts:
        for m in MS:
            for s in (_rng(os.environ.get('SEEDS', '0-11')) if m < 1 else _rng(os.environ.get('SEEDS_HI', '0-3'))):
                r = dial_features(part, m, s); o = old[(part, m, s)]
                r.update(alive=o['alive'], rho_max=o['rho_max'], z1_med=o['z1_med']); rows.append(r); print(part, m, s, flush=True)
    ref = {p: np.mean([r['prof'] for r in rows if r['part'] == p and r['m'] == 1.0], 0) for p in parts}
    for r in rows: r['F4_drift'] = float(np.abs(np.array(r['prof']) - ref[r['part']]).mean()); del r['prof']
    out = dict(rows=rows, summary={})
    for name, sel in (('kit', lambda r: r['seed'] <= 5), ('fresh', lambda r: r['seed'] >= 6)):
        H = [r for r in rows if r['m'] < 1 and sel(r)]; a = [r['alive'] for r in H]
        out['summary'][name] = {k: round(float(spearmanr([r[k] for r in H], a)[0]), 3)
                                for k in ('F1_hold', 'F2_flick', 'F3_amp', 'F4_drift', 'rho_max', 'z1_med')}
    json.dump(out, open(os.path.join(HERE, 'results', 'modemap_dial.json'), 'w'), indent=1)
    print(json.dumps(out['summary'], indent=1))


def strip(part, m, seed, L=16):
    return DN.DenseStrip([lib.load(part)] * L, m, True, np.random.default_rng(seed), loop=False)


def quiet_J(st):
    h0 = st.zeros(1); h1, _ = st.step(h0)
    v = E.VolView('s', st.W, st.A, None, lambda: h0)
    return E.jacobian(v, h0[0], h1[0])[0].double().numpy()


def pulse(st, phi, amp=0.8, L=16, T=24):
    h = st.zeros(1); sel = st.sl == 0; h[0, sel] = amp * torch.cos(st.th[sel] - phi); best = (0.0, 0.0, 0)
    for t in range(T):
        h, ar = st.step(h); a = ar[0, L - 1].numpy(); n = float(np.hypot(*a))
        if n > best[0]: best = (n, float(np.arctan2(a[1], a[0])), t + 1)
    return best


def job_relay():
    parts = os.environ.get('PARTS', 'relay_avg_s1,relay_avg_s2,relay_avg_s3').split(','); L = 16; rows = []
    for part in parts:
        for m in MS:
            for s in (_rng(os.environ.get('SEEDS', '0-5')) if m < 1 else _rng(os.environ.get('SEEDS_HI', '0-2'))):
                st = strip(part, m, s, L); J = quiet_J(st); ev = np.linalg.eigvals(J)
                sl, th, rd = st.sl.numpy(), st.th.numpy(), st.rd.numpy()
                P0 = np.zeros((st.N, 2)); P0[sl == 0, 0] = np.cos(th[sl == 0]); P0[sl == 0, 1] = np.sin(th[sl == 0])   # arrow (x, y) -> slice 0 state
                R = (rd * (sl == L - 1)[:, None]).T                                                                  # state -> slice 15 arrow
                meas = [pulse(st, phi) for phi in np.linspace(0, 2 * np.pi, 8, endpoint=False)]
                t_arr = int(np.median([x[2] for x in meas])); Tm = R @ np.linalg.matrix_power(J, t_arr) @ P0
                U, S, Vt = np.linalg.svd(Tm); Rot = U @ Vt; rot = float(np.arctan2(Rot[1, 0], Rot[0, 0]))
                errs = [((x[1] - phi + np.pi) % (2 * np.pi)) - np.pi for x, phi in zip(meas, np.linspace(0, 2 * np.pi, 8, endpoint=False))]
                rows.append(dict(part=part, m=m, seed=s, rho=float(np.abs(ev).max()), z1=float(-np.log(np.abs(1 - ev)).sum() / st.N),
                                 T_size=float(S.mean()), T_rot_deg=math.degrees(rot), t_arrive=t_arr,
                                 len_meas=float(np.mean([x[0] for x in meas])), angle_err_deg=math.degrees(float(np.angle(np.mean(np.exp(1j * np.array(errs)))))),
                                 angle_spread_deg=math.degrees(float(np.std(errs))), amp_max=transient(J, t_arr)))
                print(json.dumps(rows[-1]), flush=True)
    a = [r['len_meas'] for r in rows]
    summ = {k: round(float(spearmanr([r[k] for r in rows], a)[0]), 3) for k in ('rho', 'z1', 'T_size', 'amp_max')}
    d = [abs(((r['T_rot_deg'] - r['angle_err_deg'] + 180) % 360) - 180) for r in rows]
    summ.update(rot_within_10deg=float(np.mean(np.array(d) <= 10)), rot_err_median_deg=float(np.median(d)), n=len(rows))
    json.dump(dict(rows=rows, summary=summ), open(os.path.join(HERE, 'results', 'modemap_relay.json'), 'w'), indent=1)
    print(json.dumps(summ, indent=1))


def pulse_x(st, x, L=16, T=24):
    """a dip-code pulse: slice 0 set to arrow (x, 0); returns slice L-1's arrow x at the tick its |x| peaks"""
    h = st.zeros(1); sel = st.sl == 0; h[0, sel] = x * torch.cos(st.th[sel]); best = (0.0, 0)
    for t in range(T):
        h, ar = st.step(h); a = float(ar[0, L - 1, 0])
        if abs(a) > abs(best[0]): best = (a, t + 1)
    return best


def perp(J):
    """how perpendicular the modes are: median |cos| between pairs of eigenvectors (0 = all perpendicular), and the eigenvector condition number"""
    ev, V = np.linalg.eig(J); V = V / np.linalg.norm(V, axis=0)
    C = np.abs(V.conj().T @ V); iu = np.triu_indices(len(ev), 1)
    return float(np.median(C[iu])), float(np.linalg.cond(V))


def job_relayx():
    """M2 redone on the carried quantity (relay parts carry arrow x, 'dip code'; LOG 21:47 measured the full angle by mistake)"""
    parts = os.environ.get('PARTS', 'relay_avg_s1,relay_avg_s2,relay_avg_s3').split(','); L = 16; rows = []
    for part in parts:
        for m in MS:
            for s in (_rng(os.environ.get('SEEDS', '0-5')) if m < 1 else _rng(os.environ.get('SEEDS_HI', '0-2'))):
                st = strip(part, m, s, L); J = quiet_J(st); ev = np.linalg.eigvals(J)
                sl, th, rd = st.sl.numpy(), st.th.numpy(), st.rd.numpy()
                p0 = np.where(sl == 0, np.cos(th), 0.0); r15 = rd[:, 0] * (sl == L - 1)
                meas = {x: pulse_x(st, x) for x in (-0.8, -0.4, 0.4, 0.8)}
                t_arr = int(np.median([v[1] for v in meas.values()])); T00 = float(r15 @ np.linalg.matrix_power(J, t_arr) @ p0)
                pc, cond = perp(J)
                rows.append(dict(part=part, m=m, seed=s, rho=float(np.abs(ev).max()), z1=float(-np.log(np.abs(1 - ev)).sum() / st.N),
                                 T00=T00, t_arrive=t_arr, out={str(k): round(v[0], 3) for k, v in meas.items()},
                                 gain8=meas[0.8][0] / 0.8, sign_ok=int(sum(np.sign(v[0]) == np.sign(k) for k, v in meas.items())),
                                 perp_cos=pc, cond=cond, amp_max=transient(J, t_arr)))
                print(json.dumps(rows[-1]), flush=True)
    g = [abs(r['gain8']) for r in rows]
    summ = {k: round(float(spearmanr([abs(r[k]) if k == 'T00' else r[k] for r in rows], g)[0]), 3) for k in ('rho', 'z1', 'T00', 'amp_max', 'perp_cos', 'cond')}
    summ.update(sign_kept=float(np.mean([r['sign_ok'] == 4 for r in rows])), n=len(rows),
                linear_sign_right=float(np.mean([np.sign(r['T00']) == np.sign(r['gain8']) for r in rows])))
    json.dump(dict(rows=rows, summary=summ), open(os.path.join(HERE, 'results', 'modemap_relayx.json'), 'w'), indent=1)
    print(json.dumps(summ, indent=1))


def job_perp():
    """mode perpendicularity on the dial rings (coordinator 21:48, owner's 'randomly flying rods'): kit vs fresh"""
    D = json.load(open(os.path.join(HERE, 'results', 'modemap_dial.json')))
    for r in D['rows']:
        _, Js = LZ.jacobians(r['part'], r['m'], r['seed']); P = [perp(J) for J in Js[::6]]
        r['perp_cos'] = float(np.median([p[0] for p in P])); r['cond'] = float(np.median([p[1] for p in P])); print(r['part'], r['m'], r['seed'], flush=True)
    for name, sel in (('kit', lambda r: r['seed'] <= 5), ('fresh', lambda r: r['seed'] >= 6)):
        H = [r for r in D['rows'] if r['m'] < 1 and sel(r)]; a = [r['alive'] for r in H]
        for k in ('perp_cos', 'cond'): D['summary'][name][k] = round(float(spearmanr([r[k] for r in H], a)[0]), 3)
    A = D['rows']; D['summary']['all_m'] = {k: round(float(spearmanr([r[k] for r in A], [r['alive'] for r in A])[0]), 3) for k in ('perp_cos', 'cond', 'rho_max')}
    json.dump(D, open(os.path.join(HERE, 'results', 'modemap_dial.json'), 'w'), indent=1); print(json.dumps(D['summary'], indent=1))


def job_maps():
    out = dict(dial=[], relay=[])
    for part, m, s in (('twoway_s2', 1.0, 0), ('twoway_s2', 0.5, 1), ('twoway_s2', 0.5, 5), ('twoway_s1', 0.5, 6), ('twoway_s3', 3.0, 0)):
        d, Js = LZ.jacobians(part, m, s); rs = [np.abs(np.linalg.eigvals(J)).max() for J in Js]; ev = np.linalg.eigvals(Js[int(np.argsort(rs)[len(rs) // 2])])   # the head state with the median rho
        al = [r for f in os.listdir(os.path.join(HERE, 'results')) if f.startswith('loopzeta_twoway') for r in json.load(open(os.path.join(HERE, 'results', f)))
              if (r['part'], r['m'], r['seed']) == (part, m, s)][0]['alive']
        pc, cond = perp(Js[int(np.argsort(rs)[len(rs) // 2])])
        out['dial'].append(dict(part=part, m=m, seed=s, alive=al, rho=round(float(np.median(rs)), 3), perp_cos=round(pc, 4), cond=float('%.2g' % cond), ev=[[round(float(z.real), 4), round(float(z.imag), 4)] for z in ev]))
    for m in (0.5, 1.0, 3.0):
        st = strip('relay_avg_s3', m, 0); ev = np.linalg.eigvals(quiet_J(st))
        pc, cond = perp(quiet_J(st))
        out['relay'].append(dict(part='relay_avg_s3', m=m, seed=0, perp_cos=round(pc, 4), cond=float('%.2g' % cond), ev=[[round(float(z.real), 4), round(float(z.imag), 4)] for z in ev]))
    json.dump(out, open(os.path.join(ROOT, 'docs', 'zeta', 'modes.json'), 'w'), separators=(',', ':'))


if __name__ == '__main__':
    torch.set_num_threads(1); {'dial': job_dial, 'relay': job_relay, 'relayx': job_relayx, 'perp': job_perp, 'maps': job_maps}[os.environ.get('JOB', 'dial')]()

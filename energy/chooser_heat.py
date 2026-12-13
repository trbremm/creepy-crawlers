"""The chooser ring's slow settle as a heat question (log 2026-12-13 01:01). Nothing trained.
  JOB=kit  python energy/chooser_heat.py  -> rho / tau of one ring step at visited states of tie scenes, vs the measured first tick on the pick
  JOB=heat python energy/chooser_heat.py  -> excitatory links x K and inhibitory pool gain x G: one, kept, kept_ties, released, settle tick
Env: RUNS (checkpoint names in neurons/runs), MS, KS, GS, SCN (scene seed base: 777 = the school's test scenes, 900 = fresh), TAG
Output energy/results/chooser_<job><TAG>.json"""
import os, sys, json, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
sys.path.insert(0, os.path.join(ROOT, 'neurons'))
import chooser_school as CS, typed as TY

RUNS = os.environ.get('RUNS', 'chooser_i4pool_colsum_wta_s1_cont_cont_set4_cont_more,chooser_i4pool_colsum_wta_flc_s2_cont_cont_set4_cont_more,'
                      'chooser_i4pool_colsum_wta_flc_set4_s4,chooser_i4pool_colsum_wta_flc_set4_s5').split(',')
MS = [float(x) for x in os.environ.get('MS', '0.5,1,2,3').split(',')]
KS = [float(x) for x in os.environ.get('KS', '1').split(',')]
GS = [float(x) for x in os.environ.get('GS', '1').split(',')]
N, SCN, TAG = 16, int(os.environ.get('SCN', '777')), os.environ.get('TAG', '')
KIT_T = (1, 3, 6, 10, 20, 29)


def ring(p, m, B, k=1.0, g=1.0):
    R = TY.TypedRing(p, N, m, np.random.default_rng(SCN + 1 + N), B); R.W = R.W * k
    if R.gp is not None: R.gp = R.gp * g
    return R


def first_ticks(o, Y):
    """per tie scene: first tick the arrow is within half a column of the final pick (99 = never); as neurons/diag.py"""
    col = 2 * math.pi / N; first = []
    for j in range(CS.NSC):
        t0 = j * (CS.TON + CS.TOFF); at = CS.arrow(o[:, t0:t0 + CS.TON])
        for b in range(o.shape[0]):
            c = np.array([a for a, _ in Y[b][j]])
            if len(c) < 2: continue
            gg = torch.atan2(at[b, :, 1], at[b, :, 0]).numpy(); d = np.abs(np.remainder(c[:, None] - gg[None] + np.pi, 2 * np.pi) - np.pi) / col
            kk = d[:, -1].argmin(); bad = np.where(d[kk] >= 0.5)[0]
            first.append(int(bad[-1]) + 1 if len(bad) else 0)        # settled from this tick on (stays on the final pick to TON)
    return np.array(first)


@torch.no_grad()
def heat(p, m, k, g, B=96):
    F, Y = CS.episodes(B, N, np.random.default_rng(SCN + N)); R = ring(p, m, B, k, g)
    o = torch.stack([R.step(F[:, t, :, None]) for t in range(F.shape[1])], 1)
    r = CS.judge(o, Y, N); f = first_ticks(o, Y)
    r.update(settle_med=float(np.median(f)), settle_p75=float(np.percentile(f, 75)), settled_by8=float((f <= 8).mean()), never=float((f >= CS.TON).mean()))
    return r


def kit(p, m, B=24):
    """rho of the one-step map h -> h' (field held) at visited states, tie scenes only, scene 0"""
    F, Y = CS.episodes(96, N, np.random.default_rng(SCN + N)); tie = [b for b in range(96) if len(Y[b][0]) > 1][:B]
    F = F[tie]; R = ring(p, m, len(tie)); H = []
    with torch.no_grad():
        for t in range(CS.TON):
            if t in KIT_T: H.append(R.h.clone())
            R.step(F[:, t, :, None])
    out = {}
    for i, t in enumerate(KIT_T):
        rhos = []
        for b in range(len(tie)):
            x = F[b:b + 1, t, :, None]
            def f(h):
                R.h = h[None]; R.step(x); return R.h[0]
            J = torch.autograd.functional.jacobian(f, H[i][b]); rhos.append(float(torch.linalg.eigvals(J.double()).abs().max()))
        rho = np.array(rhos); out[t] = dict(rho_med=float(np.median(rho)), rho_p90=float(np.percentile(rho, 90)),
                                           tau_med=float(np.median(-1 / np.log(np.clip(rho, 1e-6, 0.9999)))))
    return out


if __name__ == '__main__':
    job = os.environ.get('JOB', 'heat'); res = []
    for run in RUNS:
        p = torch.load(os.path.join(ROOT, 'neurons', 'runs', run + '.pt'))
        for m in MS:
            if job == 'kit':
                r = dict(run=run, m=m, kit=kit(p, m), **{k: v for k, v in heat(p, m, 1.0, 1.0).items() if k.startswith('settle')})
                res.append(r); print(json.dumps(r), flush=True)
            else:
                for k in KS:
                    for g in GS:
                        r = dict(run=run, m=m, k=k, g=g, **heat(p, m, k, g)); res.append(r); print(json.dumps(r), flush=True)
    os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
    json.dump(res, open(os.path.join(HERE, 'results', f'chooser_{job}{TAG}.json'), 'w'), indent=1)

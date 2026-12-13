"""Grow the leg inside the critters bug (log 2026-12-13 1418 ranked next test 1; GROWING.md). Live body, fresh worlds.

Body change (the skill): STRONG multiplies every leg's swing command in the body (stronger swing muscles after a molt), so the leg must
learn to swing STRONG times less. KAPPA-style control: STRONG=1 (nothing new; the small leg only makes up for being sparse, = log 1126).
Every leg strip is one lineage per world: a 1x cloud (jitter 0.05) and the ½x cloud of every 2nd point of it (grow_survey.subset).
Learning (stand-in for live learning, offline): one gain per receiving point fitted on recorded leg inputs (legwhy.teacher_inputs, seed 777,
disjoint from the bug's worlds) so the leg's outputs match the 1x leg with its swing divided by STRONG. Sleep: the same fit toward the
past self's own outputs on the same recorded inputs. Practice: SHORT steps of the task fit from the sleep / from the genome.
ARM: small_genome, small_learned (the ½x leg), grown_genome, grown_keep, grown_sleep, grown_gated, grown_relearn (the 1x leg),
     grown_sleep_practice, grown_practice, grown_keep_practice (added after the first results).
  STRONG=1.6 ARM=grown_sleep BUG=A WORLDS=10 python library/grow_bug.py   -> results/grow_bug/<BUG>_s<STRONG>_<ARM>.json"""
import os, sys, json, time
os.environ.setdefault('LEGARM', 'settle-grow')
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bug_density as BD, legwhy as LW, grow_survey as G, fieldpart as FP, compose as CP
import bug as BG
STRONG = float(os.environ.get('STRONG', '1.6')); ARM = os.environ.get('ARM', 'grown_sleep'); SHORT = int(os.environ.get('SHORT', '15'))
FSTEPS = int(os.environ.get('FIT_STEPS', '150')); OUT = f'{HERE}/results/grow_bug'; os.makedirs(OUT, exist_ok=True)
INFO = []


@torch.enable_grad()
def fit(st, target, g0=None, steps=FSTEPS, seed=0):
    """one gain per receiving part point so st's outputs on recorded inputs match target(X) (as legwhy.settle 'point')"""
    X, _ = LW.teacher_inputs(); y = target(X).detach(); g0 = torch.ones(st.N) if g0 is None else g0.clone()
    e = torch.zeros(st.N, requires_grad=True); opt = torch.optim.Adam([e], lr=0.05); part = (~st.isf).float(); rng = np.random.default_rng(seed + 1); crop = 80
    for it in range(steps):
        idx = torch.tensor(rng.integers(0, X.shape[0], 8)); w0 = int(rng.integers(0, X.shape[1] - crop))
        st.W = st.W0 * (g0 * (1 + part * torch.tanh(e)))[:, None]; h = st.zeros(8); out = []
        for t in range(crop): h, ar = st.step(h, X[idx, w0 + t]); out.append(ar[:, LW.OUTS, 0])
        loss = ((torch.stack(out, 1) - y[idx, w0:w0 + crop])[:, 10:] ** 2).mean(); opt.zero_grad(); loss.backward(); opt.step()
    g = (g0 * (1 + part * torch.tanh(e))).detach(); st.W = st.W0 * g[:, None]; return g


def outs(st, g=None):
    st.W = st.W0 if g is None else st.W0 * g[:, None]; return lambda X: LW.run(st, X)


def build(slots, m, rng, loop=False, mode=None):
    p = next(x for x in slots if x is not None)
    top = FP.CloudStrip(slots, 1.0, rng, loop=loop); top.keep = torch.arange(top.N); top.W0 = top.W.clone()
    small = G.subset(top, 2)
    ref = FP.CloudStrip(slots, 1.0, np.random.default_rng(0), sigma=0.0); ref.W0 = ref.W.clone()
    scale = torch.tensor([1.0 / STRONG, 1.0])
    target = lambda X: LW.run(ref, X) * scale
    if ARM == 'small_genome': return small
    gs = fit(small, target)
    if ARM == 'small_learned': small.W = small.W0 * gs[:, None]; return small
    if ARM == 'grown_genome': return top
    if ARM == 'grown_relearn': fit(top, target); return top
    gk = G.carry(small, gs, top)
    if ARM == 'grown_keep': top.W = top.W0 * gk[:, None]; return top
    if ARM == 'grown_keep_practice': fit(top, target, g0=gk, steps=SHORT, seed=5); return top
    past = outs(small, gs)
    with torch.no_grad():
        X, _ = LW.teacher_inputs(); yb = outs(top)(X); a = float(((past(X) - yb)[:, 10:] ** 2).mean()); b = float(((outs(small)(X) - yb)[:, 10:] ** 2).mean())
        small.W = small.W0 * gs[:, None]
    yp = past(X).detach(); past_t = lambda X_: yp
    INFO.append(dict(learned_vs_grown=a, small_vs_grown=b))
    if ARM == 'grown_practice': fit(top, target, steps=SHORT, seed=5); return top
    sleep = ARM in ('grown_sleep', 'grown_sleep_practice') or (ARM == 'grown_gated' and a > b)
    if sleep: gsl = fit(top, past_t, g0=gk); top.W = top.W0 * gsl[:, None]
    if ARM == 'grown_sleep_practice' or ARM == 'grown_gated': fit(top, target, g0=(gsl if sleep else None), steps=SHORT, seed=5)
    return top


class Built:
    def __new__(cls, slots, m, rng, loop=False, mode='grow'): return build(slots, m, rng, loop)


LW.Settled = Built
_step = CP.Brain.step
def strong_step(self, *a, **k):
    act, s0 = _step(self, *a, **k); act = act.copy(); act[:, 0] = act[:, 0] * STRONG; return act, s0
CP.Brain.step = strong_step


def main():
    BD.SWAP[:] = ['legs']; BD.MODS[:] = ['legs']; BD.LEGPART = os.environ.get('LEGPART', 'leg_field_half2_s3')
    sp = BD.make_spec(BD.BUG, BD.NS, BD.SWAP); res = []; t0 = time.time()
    for w in range(BD.WORLDS):
        ws = BD.WBASE + w; rng = np.random.default_rng(ws + 7919)
        n0 = len(INFO); br = BD.DBrain(sp, 0.5, BD.MODS, rng); r = BG.day(br, BD.NS, ws)
        res.append(dict(world=ws, gate=INFO[n0:], **r)); print(f"{ARM} s{STRONG:g} world {ws}: food {r['eaten']} {time.time() - t0:.0f}s", flush=True)
    e = [r['eaten'] for r in res]
    print(f'{BD.BUG} {ARM} STRONG {STRONG:g}: food {np.mean(e):.2f} sd {np.std(e):.2f} ({len(e)} worlds)', flush=True)
    json.dump(dict(bug=BD.BUG, arm=ARM, strong=STRONG, short=SHORT, fit_steps=FSTEPS, legpart=BD.LEGPART, worlds=res, food=float(np.mean(e))),
              open(f'{OUT}/{BD.BUG}_s{STRONG:g}_{ARM}{os.environ.get("TAG", "")}.json', 'w'), indent=1)


if __name__ == '__main__':
    main()

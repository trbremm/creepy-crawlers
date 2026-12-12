"""Export the meadow brain's parts for the browser toy (docs/decide/). Nothing is trained here.
Per seed k (1-3): the shelf eye chi_mirpair_s<k> (vision/stack.Stack, N 24, density 1), the shelf hold cell hold_d97_avg_s<k>, the two gate
cells (GATES, default gate_{flee,rest}_v2_avg_s<k>), the rest latch's compare part (CMP, compare_g4_avg_s<k>), the memory thread's ring bit (bit_ring_b4_s2, ring of 4 + write slice) and the two-way
chain of the drive integrators (decide/integrator.py IPART, forward and backward link sets), each as
sparse link lists so the page only steps them. Also a reference: Python brain outputs on recorded observations (world 9000, 300 ticks)
for every seed and memory, to check the JS brain against (decide/toy_test.js).
  GATES=gate_{job}_v2_avg_s{k} python decide/export_js.py   -> docs/decide/decide_parts.js"""
import os, sys, json
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import meadow as WD, choose as CH, lib
import density as DN
R = lambda a, n=5: np.round(np.asarray(a, float), n).tolist()
GATES = os.environ.get('GATES', 'gate_{job}_v2_avg_s{k}')
CMP = os.environ.get('CMP', 'compare_g4_avg_s{k}')      # the rest latch's trained comparators (library/compare_school.py; log 2026-12-12 21:34)


def sparse(W):
    W = W.detach().numpy(); I, J = np.nonzero(np.abs(W) > 1e-7); return dict(i=I.tolist(), j=J.tolist(), w=R(W[I, J], 6))


def strip(st, out):
    fw = st.fw.detach().numpy()
    if fw.shape[1] == 0: fi, fc = -np.ones(st.N, int), np.zeros((st.N, 2))          # a closed ring: no field slices
    else: fi = np.where(np.abs(fw).sum(2) > 0, np.arange(fw.shape[1])[None], -1).max(1); fc = np.stack([fw[k, max(f, 0)] for k, f in enumerate(fi)])
    return dict(n=st.N, W=sparse(st.W), base=R(st.base.detach()), A=R(st.A.detach()), isf=st.isf.int().tolist(), sl=st.sl.tolist(),
                rd=R(st.rd.detach()), fi=fi.tolist(), fc=R(fc), out=out)


def eye(k):
    import peer as P
    S = P.EyeB(k, 1).S
    return dict(n=S.n, W=sparse(S.W), col=S.col.tolist(), gin=R(S.gin[:, 0].detach()), bias=R(S.bias.detach()), A=R(S.A.detach()),
                ro=R((S.ro * S.rw).detach()), c=float(S.c[0]))


def urges(k):
    """the dial's urge numbers for seed k: the ES best (decide/results/dial_es_s<k>.json) if it exists, else the by-eye start"""
    f = os.path.join(HERE, 'results', f'dial_es_s{k}.json')
    return json.load(open(f))['best'] if os.path.exists(f) else [0.4, 1, 3, 1, 0.5, 0.5]


def dial_export(k):
    import twoway as TW, dial as DL
    p = lib.load(f'twoway_s{k}'); r = lambda: np.random.default_rng(0)
    fw = DN.DenseStrip([p] * DL.DN_SL, 1.0, True, r(), loop=True); bw = DN.DenseStrip([TW.flip(p)] * DL.DN_SL, 1.0, True, r(), loop=True)
    return dict(fw=strip(fw, 0), Wb=sparse(bw.W), n=DL.DN_SL, part=f'twoway_s{k}', urge=[round(float(x), 5) for x in urges(k)])


def reference(k, latch, drives='scaffold', dial=False):
    os.environ['LATCH'] = latch; os.environ['DRIVES'] = drives
    if dial: os.environ['DPART'] = f'twoway_s{k}'; os.environ['URGE'] = ','.join(str(x) for x in urges(k))
    arm = 'sel:' + '+'.join(GATES.format(job=j, k=k) for j in ('flee', 'rest'))
    if dial: arm = 'dial'
    m = WD.Meadow([9000 + k]); b = CH.Brain(arm, k); b.reset(1); rows = []
    for t in range(300):
        o = m.obs(); a, s = b.step(o)
        rows.append(dict(fe=R(o['food_eye'][0], 6), se=R(o['spider_eye'][0], 6), h=round(float(o['hunger'][0]), 6), f=round(float(o['fatigue'][0]), 6),
                         a=R(a[0], 6), s=round(float(s[0]), 6), gf=round(float(b.last['gf'][0]), 6), gr=round(float(b.last['gr'][0]), 6),
                         fear=round(float(b.last['fear'][0]), 6), held=round(float(b.last['held'][0]), 6),
                         v=round(float(o['speed'][0]), 6), ate=int(o['ate'][0]), al=bool(o['alive'][0]), dh=round(float(b.dr[0][0]), 6), df=round(float(b.dr[1][0]), 6),
                         **(dict(dd=int(b.dial.dirn[0])) if dial else {})))
        m.step(a, s)
    for e in ('LATCH', 'DRIVES', 'DPART', 'URGE'): os.environ.pop(e, None)
    return dict(seed=k, latch=latch, drives=drives, arm=arm, rows=rows)


if __name__ == '__main__':
    rng0 = np.random.default_rng(0)
    seeds = {}
    for k in (1, 2, 3):
        hold = DN.DenseStrip([None] + [lib.load(f'hold_d97_avg_s{k}')] * 2, 1.0, True, rng0)
        gates = {j: strip(DN.DenseStrip([None, lib.load(GATES.format(job=j, k=k)), None], 1.0, True, rng0), 1) for j in ('flee', 'rest')}
        cn = CMP.format(k=k); cmp = dict(strip(DN.DenseStrip([None, lib.load(cn), None], 1.0, True, rng0), 1), gain=lib.meta(cn)['port']['gain'], part=cn)
        seeds[k] = dict(eye=eye(k), hold=strip(hold, 1), gates=gates, names={j: GATES.format(job=j, k=k) for j in ('flee', 'rest')}, dial=dial_export(k), cmp=cmp)
    bit = strip(DN.DenseStrip([None] + [lib.load('bit_ring_b4_s2')] * 4, 1.0, True, rng0, loop=True), 1)
    import integrator as IG, twoway as TW
    tp = TW.Tape(lib.load(IG.IPART), IG.NS, 1.0, 0, 1)
    fwd = DN.DenseStrip([None] + [lib.load(IG.IPART)] * IG.NS + [None], 1.0, True, rng0); bwd = DN.DenseStrip([None] + [TW.flip(lib.load(IG.IPART))] * IG.NS + [None], 1.0, True, rng0)
    tape = dict(fw=strip(fwd, 1), Wb=sparse(bwd.W), ns=IG.NS, FULL=IG.FULL, part=IG.IPART)
    W = WD
    out = dict(consts=dict(R=W.R, NFOOD=W.NFOOD, DT=W.DT, SECS=W.SECS, VMAX=W.VMAX, TURN_K=W.TURN_K, TURN_MAX=W.TURN_MAX, STARVE=W.STARVE, EAT_E=W.EAT_E,
                           EAT_D=W.EAT_D, TIRE=W.TIRE, REST_F=W.REST_F, STILL=W.STILL, NS=IG.NS, EXH_V=W.EXH_V, EXH_OFF=W.EXH_OFF, SPIDER_V=W.SPIDER_V, WANDER_V=W.WANDER_V,
                           CHASE_D=W.CHASE_D, CHASE_T=W.CHASE_T, TIRED_T=W.TIRED_T, CATCH=W.CATCH, N=W.N, SEE=W.SEE, SIZE=W.SIZE,
                           GEYE=CH.GEYE, EXPLORE=CH.EXPLORE, LATCH_ON=CH.LATCH_ON, LATCH_OFF=CH.LATCH_OFF, ALPHA=float(DN.PT.ALPHA)),
               seeds=seeds, bit=bit, tape=tape, ref=[reference(k, l) for k in (1, 2) for l in ('hand', 'bit')] + [reference(k, 'bit', 'chain') for k in (1, 2)] + [reference(k, 'bit', 'chain', True) for k in (1, 3)] + [reference(k, 'cmp:' + CMP.format(k=k), 'chain', True) for k in (1, 2, 3)], gates=GATES, dialRate=1.5,
               source='decide/export_js.py from library/parts (gates, hold, compare_g4_avg_s*, bit_ring_b4_s2) and vision/runs/chi_mirpair_s*')
    path = os.path.join(HERE, '..', 'docs', 'decide', 'decide_parts.js'); os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w').write('window.DECIDE_PARTS=' + json.dumps(out, separators=(',', ':')) + ';\n'); print('wrote', path, os.path.getsize(path), 'bytes')

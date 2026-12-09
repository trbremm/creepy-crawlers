"""Export the fruit fly's trained parts for the browser toy (docs/fly/). Nothing is trained here.
For each seed: the arrow adder (shelf sum_avg_s<seed>) built as library/density.DenseStrip at density 1 and 2 (one jitter draw), and the
mirror-paired bearing eye (vision/runs/chi_mirpair_s<seed>) built as vision/stack.Stack at density 1, written as sparse link lists, so the
page only steps them (h <- (1 - ALPHA) h + ALPHA tanh(A h + W h + drive)). Also a reference flight (fly.py world, 3 s, ticks recorded)
to check the JS against.
  python fly/export_js.py    -> docs/fly/fly_parts.js"""
import os, sys, json
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import fly as F
R = lambda a, n=5: np.round(np.asarray(a, float), n).tolist()


def sparse(W):
    W = W.detach().numpy(); I, J = np.nonzero(np.abs(W) > 1e-7); return dict(i=I.tolist(), j=J.tolist(), w=R(W[I, J], 6))


def adder(seed, m):
    st = F.DN.DenseStrip([None, F.lib.load(f'sum_avg_s{seed}'), None], m, True, np.random.default_rng(1000 + seed))
    fw = st.fw.detach().numpy()
    return dict(n=st.N, W=sparse(st.W), base=R(st.base.detach()), A=R(st.A.detach()), isf=st.isf.int().tolist(), sl=st.sl.tolist(),
                rd=R(st.rd.detach()), fa=R(fw[:, 0]), fb=R(fw[:, 1]))


def cell(name, m=1.0, seed=1):
    st = F.DN.DenseStrip([None, F.lib.load(name), F.lib.load(name)], m, True, np.random.default_rng(2000 + seed)); fw = st.fw.detach().numpy()
    return dict(n=st.N, W=sparse(st.W), base=R(st.base.detach()), A=R(st.A.detach()), isf=st.isf.int().tolist(), sl=st.sl.tolist(),
                rd=R(st.rd.detach()), fa=R(fw[:, 0]), fb=R(np.zeros_like(fw[:, 0])))


def eye(seed):
    S = F.Eye(seed).S
    return dict(n=S.n, W=sparse(S.W), col=S.col.tolist(), gin=R(S.gin[:, 0].detach()), bias=R(S.bias.detach()), A=R(S.A.detach()),
                ro=R((S.ro * S.rw).detach()), c=float(S.c[0]))


def reference(seed):
    b = F.make('part', seed, 1.0, 'part', 0); r, tr = F.world(b, 500, 3.0, record=20); return dict(seed=seed, eaten=r['eaten'], tr=tr)


def reference_brake(seed):
    b = F.make('part', seed, 1.0, 'part', 0, 'part'); r, tr = F.world(b, 500, 2.0, record=20); return dict(seed=seed, eaten=r['eaten'], tr=tr)


if __name__ == '__main__':
    out = dict(W=F.W, consts=dict(NOM=F.NOM, ROOM=F.ROOM, EAT=F.EAT, FR=F.FR, SUB=F.SUB, ALPHA=float(F.E.W2.ALPHA), DT=F.DT, G=F.G,
               M=F.FL.M, R=F.FL.R, S=F.FL.S, F=F.FL.F, R2=F.FL.R2, RHO=F.FL.RHO, I=F.FL.I.tolist(), BTR=F.FL.BTR, AOA=float(F.FL.AOA), PHI_HOVER=F.FL.PHI_HOVER),
               seeds={s: dict(adder={'1': adder(s, 1.0), '2': adder(s, 2.0)}, eye=eye(s), loom={'1': cell(f'loom_avg_s{s}', 1.0, s), '2': cell(f'loom_avg_s{s}', 2.0, s)},
                             nangle={'1': cell('nangle_avg3x_s2', 1.0, s), '2': cell('nangle_avg3x_s2', 2.0, s)}) for s in (1, 2, 3)}, ref=reference(1), ref_brake=reference_brake(1), D_NEAR=F.D_NEAR, D_FAR=F.D_FAR,
               source='fly/export_js.py from library/parts/sum_avg_s*.pt and vision/runs/chi_mirpair_s*.pt')
    path = os.path.join(HERE, '..', 'docs', 'fly', 'fly_parts.js'); os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w').write('window.FLY_PARTS=' + json.dumps(out, separators=(',', ':')) + ';\n'); print('wrote', path, os.path.getsize(path), 'bytes')

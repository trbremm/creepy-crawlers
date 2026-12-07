"""Modes of trained looping volumes at several lengths (owner, 2026-12-07: "would eigen decomposition on stable clusters help us find a way in this?").
No training. For each trained volume (wrap-round addition, one number per point) and each length T, the update is linearised around a settled state:
    h <- (1 - a) h + a tanh(u),  u = A h + W h + drive   =>   J = (1 - a) I + a diag(1 - tanh(u)^2) (A I + W)
Eigenvalues of J near 1 are slow modes: patterns of activity that persist (what holds and passes the carry); |lambda| < 1 means the state is stable.
(1) Uniform input (the same bit pair in every slice): the settled state is the same in every slice, J is the same block repeated round the loop, and
    its modes are waves round the loop. For a wave that turns by q per slice the 16 x 16 block M(q) = sum_o J_o e^{i q o} gives its 16 eigenvalues.
    The curve of these against q is the volume's 'dispersion curve'. If growing the volume leaves every neighbourhood the same, the curve is the same
    at every length (the loop must pass this by construction: a check of the code). The bent ring may not.
(2) Real sums: the full J at the state reached after the usual settling (3 steps per slice); its slowest modes and how settled the state is.
   GEO=<cyl_loop|torus> AXIS=<0|1> python review_spectra.py  -> results_<geo>_A<axis>.json"""
import os, sys, json, math
os.environ.setdefault('D', '1')
RIB = os.environ.get('RIBBON', os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, RIB)
import numpy as np, torch
import wave2 as W2, modadd as MA
torch.set_num_threads(1); K = W2.K; GEO, AX = W2.GEO, W2.AXIS; LENGTHS = (8, 16, 32, 64, 128); QF = np.linspace(0, np.pi, 129)


def coupling(net, T):
    I, J, bd, ax, N = net.bands(T); w = (bd * net.B[:, 0, 0]).sum(1)
    if AX: w = w + (bd * ax[:, None] * net.G[:, 0, 0]).sum(1)
    Wm = torch.zeros(N, N); Wm.index_put_((I, J), w, accumulate=True); return Wm.double().numpy()


def drive(net, bits):                                  # bits (T, 2) of 0/1 -> (T*K,)
    x = 2 * bits.astype(float) - 1; gin = net.gin[:, 0, :].double().numpy(); b = net.bias[:, 0].double().numpy()
    return (x[:, None, :] * gin[None]).sum(-1).reshape(-1) + np.tile(b, len(bits))


def settle(Wm, A, dr, steps, h=None):
    a = W2.ALPHA; h = np.zeros_like(dr) if h is None else h
    for _ in range(steps): h = (1 - a) * h + a * np.tanh(A * h + Wm @ h + dr)
    u = A * h + Wm @ h + dr; res = np.abs((1 - a) * h + a * np.tanh(u) - h).max(); return h, u, res


def jac(Wm, A, u):
    a = W2.ALPHA; N = len(u); return (1 - a) * np.eye(N) + a * (1 - np.tanh(u) ** 2)[:, None] * (A * np.eye(N) + Wm)


@torch.no_grad()
def main():
    out = {}
    for seed in (1, 2, 3):
        net = W2.Vol(seed); net.load_state_dict(torch.load(f'{RIB}/runs/modadd_{GEO}_D1_A{AX}_s{seed}.pt')['state']); A = float(net.A[0, 0])
        acc = json.load(open(f'{RIB}/results/modadd_{GEO}_D1_A{AX}_s{seed}.json'))['test']
        for T in LENGTHS:
            Wm = coupling(net, T); r = dict(exact=acc[str(T)]['S']['exact'])
            # (1) uniform input: dispersion curves
            for name, pair in (('00', (0, 0)), ('01', (0, 1)), ('11', (1, 1))):
                dr = drive(net, np.tile(np.array(pair), (T, 1))); h, u, res = settle(Wm, A, dr, 400); Jm = jac(Wm, A, u)
                blocks = {o: Jm[0:K, ((o % T) * K):((o % T) * K + K)] for o in range(-2, 3)}
                curve = [sorted(np.abs(np.linalg.eigvals(sum(B * np.exp(1j * q * o) for o, B in blocks.items()))), reverse=True) for q in QF]
                r[f'u{name}'] = dict(res=float(res), h0=[float(v) for v in h[:K]], curve=[[float(v) for v in c] for c in curve], lead=float(max(c[0] for c in curve)))
            # (2) real sums
            rng = np.random.default_rng(7 + T); leads = []; slow = []; ress = []
            if T <= 64:
                for _ in range(3):
                    bits = rng.integers(0, 2, (T, 2)); h, u, res = settle(Wm, A, drive(net, bits), 3 * T); ev = np.sort(np.abs(np.linalg.eigvals(jac(Wm, A, u))))[::-1]
                    leads.append(float(ev[0])); slow.append(int((ev > 0.9).sum())); ress.append(float(res))
                r['sums'] = dict(lead=leads, n_slow=slow, residual=ress)
            out[f's{seed}_T{T}'] = r
            print(f"{GEO} axis {AX} seed {seed} T {T:3d} | exact {r['exact']:.2f} | uniform 00/01/11: slowest mode |lambda| {r['u00']['lead']:.4f} {r['u01']['lead']:.4f} {r['u11']['lead']:.4f}, settled to {max(r[k]['res'] for k in ('u00','u01','u11')):.1e}"
                  + (f" | real sums: slowest {max(leads):.4f}, modes above 0.9: {slow}, residual {max(ress):.1e}" if leads else ''), flush=True)
    json.dump(out, open(f'{RIB}/results/review_spectra_{GEO}_A{AX}.json', 'w'))


if __name__ == '__main__':
    main()

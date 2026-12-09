"""Chooser picks, dial holds (thread "Add neuron types", 2026-12-09 evening; coordinator: combine the inhibitory chooser with the decision
thread's choice dial, PR 98). No training: two existing parts joined by their arrows.

The typed chooser ring (neurons/typed.py, a trained run in neurons/runs/) hears the options and lights one; its ring arrow U is the urge
arrow of the dial (decide/dial.py Chooser.step_arrow: torque |U| sin(angle(U) - head), one slice turn per tick at most, held otherwise).
The answer is the dial's head angle. Release: the chooser's arrow falls to nothing after the options vanish; the head stays where it is
(the dial has no "none"), so the board reports "none" while |U| < UMIN.

Scored on the chooser school's test scenes (N 16, 288 scenes, 130 with ties). Because the dial's head rests on its slice grid (12 slices,
30 deg), the comparison uses WHICH option is chosen: the option (peak) nearest to the answer angle. 'pick' = that option is a right one
(within TIE of the best), at the last on-tick; 'kept' = the same option is nearest on every tick from SETK to the end of the options;
'right_kept' = both. The chooser alone is scored the same way (its arrow angle), so the two can be compared.
  CHOOSER=<run> GAIN=4 DRATE=1.5 python neurons/chooser_dial.py   -> neurons/results/chooser_dial_<run>_g<GAIN>.json"""
import os, sys, json, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
for p in (HERE, os.path.join(ROOT, 'decide')):
    if p not in sys.path: sys.path.insert(0, p)
import typed as TY, chooser_school as CS, dial as DL
torch.set_num_threads(1)
CHOOSER = os.environ.get('CHOOSER', 'chooser_i4pool_colsum_wta_s1_cont_cont_set4_cont_more')
GAIN, UMIN = float(os.environ.get('GAIN', '4')), float(os.environ.get('UMIN', '0.05'))
CS.TON = int(os.environ.get('TON', CS.TON))         # longer holds (the dial's turning time is then a small share)
SETKS = tuple(int(v) for v in os.environ.get('SETKS', '8,12,16').split(','))


def nearest(c, g):
    return int(np.argmin(np.abs(np.remainder(np.asarray(c) - g + np.pi, 2 * np.pi) - np.pi)))


@torch.no_grad()
def run(m, seed=777 + 16, B=96, N=16):
    F, Y, P = episodes_with_peaks(B, N, np.random.default_rng(seed))
    R = TY.TypedRing(torch.load(f'{HERE}/runs/{CHOOSER}.pt'), N, m, np.random.default_rng(seed + 1), B)
    D = DL.Chooser(B, m, seed=seed % 97); T = F.shape[1]; ang_c = np.zeros((B, T)); ang_d = np.zeros((B, T)); ulen = np.zeros((B, T))
    for t in range(T):
        o = R.step(F[:, t, :, None]); U = CS.arrow(o).numpy(); ulen[:, t] = np.hypot(U[:, 0], U[:, 1])
        D.step_arrow(GAIN * U); ang_c[:, t] = np.arctan2(U[:, 1], U[:, 0]); ang_d[:, t] = D.d.angle()
    out = {}
    for who, A in (('chooser', ang_c), ('board', ang_d)):
        rows = []
        for j in range(CS.NSC):
            t0 = j * (CS.TON + CS.TOFF)
            for b in range(B):
                peaks = P[b][j]; right = [nearest(peaks, a) for a, _ in Y[b][j]]
                ch = [nearest(peaks, A[b, t0 + t]) for t in range(CS.TON)]
                pick = ch[-1] in right; tie = len(right) > 1
                kept = {s: len(set(ch[s:])) == 1 for s in SETKS}
                rows.append((pick, tie, *[kept[s] for s in SETKS], *[kept[s] and pick for s in SETKS], ulen[b, t0 + CS.TON + 5:t0 + CS.TON + CS.TOFF].mean() < UMIN))
        r = np.array(rows, bool); tie = r[:, 1]
        res = dict(pick=float(r[:, 0].mean()), pick_ties=float(r[tie, 0].mean()), released_U=float(r[:, -1].mean()))
        for i, s in enumerate(SETKS):
            res[f'kept{s}'] = float(r[:, 2 + i].mean()); res[f'kept{s}_ties'] = float(r[tie, 2 + i].mean())
            res[f'right_kept{s}_ties'] = float(r[tie, 2 + len(SETKS) + i].mean())
        out[who] = res
    return out


def episodes_with_peaks(B, N, rng):
    """CS.episodes, also returning every peak's centre per scene (the options), drawn from the same rng stream"""
    st = rng.bit_generator.state; F, Y = CS.episodes(B, N, rng)
    rng2 = np.random.default_rng(); rng2.bit_generator.state = st; P = []
    for b in range(B):
        ps = []
        for j in range(CS.NSC):
            k = int(rng2.integers(1, 6)); c = rng2.uniform(0, 2 * np.pi, k); rng2.uniform(0.6, 5.0 if CS.WIDE else 2.0, k); h = rng2.uniform(0.25, 1.0, k)
            if k > 1 and rng2.random() < CS.TIEP:
                n = min(k, int(rng2.integers(2, 4))); rng2.uniform(0.5, 1.0); rng2.random(n)
            if CS.WIDE: rng2.uniform(0.15, 1.0)
            if CS.WIDE: rng2.random(k)
            for t in range(0, CS.TON, CS.FLICK): rng2.uniform(-1, 1, k)
            ps.append(list(c))
        P.append(ps)
    for b in range(B):                                       # check: every right answer is one of the peaks
        for j in range(CS.NSC):
            for a, _ in Y[b][j]: assert min(abs(math.remainder(a - c, 2 * math.pi)) for c in P[b][j]) < 1e-6 or len(Y[b][j]) == 1
    return F, Y, P


def main():
    res = {f'm{m:g}': run(m) for m in (0.5, 1.0, 2.0, 3.0)}
    for k, v in res.items(): print(k, {w: {a: round(b, 2) for a, b in d.items()} for w, d in v.items()})
    json.dump(dict(chooser=CHOOSER, gain=GAIN, ton=CS.TON, setks=SETKS, drate=os.environ.get('DRATE', '1.5'), dial=DL.DPART, res=res),
              open(f'{HERE}/results/chooser_dial_{CHOOSER}_g{GAIN:g}_ton{CS.TON}.json', 'w'), indent=1)


if __name__ == '__main__':
    main()

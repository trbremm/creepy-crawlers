"""Hive 3.0 judge: propose while the ranking is reliable, re-judge while it is not.

Motion, fresh worlds; candidates judged on a shared world sequence (paired). Budget in world-evaluations.
python choosing/gate.py [--verify]   -> choosing/gate.json
"""
import json
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from choosing.law import BANK, score  # noqa: E402

OUT = Path(__file__).resolve().parent / "gate.json"
MAXW = 6


def gate(F, worlds, order, budget, z=2.0):
    """F: world x recipe. worlds: the judge's world sequence. order: proposal order of recipes."""
    tested = {}                      # recipe -> list of scores on worlds[0..]
    nxt = 0
    spent = 0
    rejudges = 0
    def propose():
        nonlocal nxt, spent
        r = order[nxt]; nxt += 1; spent += 1
        tested[r] = [F[worlds[0], r]]
    for _ in range(min(4, budget)):
        propose()
    while spent < budget:
        ranked = sorted(tested, key=lambda r: np.mean(tested[r]))
        a, b = ranked[0], ranked[1]
        n = min(len(tested[a]), len(tested[b]))
        reliable = False
        if n >= 2:
            d = np.array(tested[b][:n]) - np.array(tested[a][:n])
            se = d.std(ddof=1) / np.sqrt(n)
            reliable = d.mean() > z * se
        if reliable or (len(tested[a]) >= MAXW and len(tested[b]) >= MAXW):
            if nxt < len(order):
                propose(); continue
        c = a if len(tested[a]) <= len(tested[b]) else b
        if len(tested[c]) >= MAXW:
            c = b if c == a else a
        if len(tested[c]) >= MAXW:
            propose(); continue
        tested[c].append(F[worlds[len(tested[c])], c]); spent += 1; rejudges += 1
    # final pick: best mean over the worlds it shares with every rival is too strict; use own mean
    pick = min(tested, key=lambda r: np.mean(tested[r]))
    return pick, list(tested), rejudges


def _f(z):
    return z * _Phi(z) + np.exp(-z * z / 2) / np.sqrt(2 * np.pi)


def _Phi(z):
    from math import erf, sqrt
    return 0.5 * (1 + erf(z / sqrt(2)))


def kg(F, worlds, order, budget, mu0, tau0, sigma):
    """Knowledge-gradient judge: spend where the expected improvement of the final pick is largest."""
    obs = {}
    nxt = 0
    rejudges = 0
    def post(r):
        x = obs[r]
        prec = 1 / tau0 ** 2 + len(x) / sigma ** 2
        return (mu0 / tau0 ** 2 + sum(x) / sigma ** 2) / prec, 1 / prec
    def value(m, v, best_other):
        # sd of the change in this mean from one more observation
        st = np.sqrt(v - 1 / (1 / v + 1 / sigma ** 2))
        return st * _f(-abs(m - best_other) / st) if st > 0 else 0.0
    for _ in range(budget):
        beliefs = {r: post(r) for r in obs}
        means = sorted((m, r) for r, (m, v) in beliefs.items())
        def best_except(r):
            for m, q in means:
                if q != r:
                    return m
            return np.inf
        cand = []
        for r, (m, v) in beliefs.items():
            if len(obs[r]) < MAXW:
                cand.append((value(m, v, best_except(r)), r))
        if nxt < len(order):
            bo = means[0][0] if means else np.inf
            cand.append((value(mu0, tau0 ** 2, bo) if means else np.inf, None))
        _, r = max(cand, key=lambda c: c[0])
        if r is None:
            r = order[nxt]; nxt += 1
            obs[r] = [F[worlds[0], r]]
        else:
            obs[r].append(F[worlds[len(obs[r])], r]); rejudges += 1
    pick = min(obs, key=lambda q: post(q)[0])
    return pick, list(obs), rejudges


def fixed(F, worlds, order, n, k, two=0):
    S = order[:n]
    if two:
        d = F[worlds[0], S]
        top = S[np.argsort(d)[:two]]
        return top[np.argmin(F[worlds[:2]][:, top].mean(0))], S
    return S[np.argmin(F[worlds[:k]][:, S].mean(0))], S


def run(reps=3000):
    F = score(np.load(BANK)["fresh"])
    W, N = F.shape
    tr = score(np.load(BANK)["train"]).mean(0)
    mu0, tau0, sigma = float(tr.mean()), float(tr.std()), 1.867
    rng = np.random.default_rng(20261216)
    out = {}
    for B in (12, 24):
        pols = {f"{B}x1": (B, 1, 0), f"{B // 2}x2": (B // 2, 2, 0), f"{B // 3}x3": (B // 3, 3, 0),
                f"{B - 2}x1+top2": (B - 2, 1, 2)}
        acc = {k: [] for k in list(pols) + ["gate", "kg"]}
        found = {k: [] for k in acc}
        rej, rejk = [], []
        for _ in range(reps):
            perm = rng.permutation(W)
            worlds, exam = perm[:MAXW], perm[MAXW:]
            t = F[exam].mean(0)
            order = rng.permutation(N)
            for name, (n, k, two) in pols.items():
                p, S = fixed(F, worlds, order, n, k, two)
                acc[name].append(t[p]); found[name].append(t[np.array(S)].min())
            p, S, r = gate(F, worlds, order, B)
            acc["gate"].append(t[p]); found["gate"].append(t[np.array(S)].min()); rej.append(r / B)
            p, S, r = kg(F, worlds, order, B, mu0, tau0, sigma)
            acc["kg"].append(t[p]); found["kg"].append(t[np.array(S)].min()); rejk.append(r / B)
        out[str(B)] = {k: dict(chosen=float(np.mean(v)), found=float(np.mean(found[k])),
                               se=float(np.std(v) / np.sqrt(reps))) for k, v in acc.items()}
        out[str(B)]["gate"]["rejudge_share"] = float(np.mean(rej))
        out[str(B)]["kg"]["rejudge_share"] = float(np.mean(rejk))
    return out


if __name__ == "__main__":
    res = json.loads(json.dumps(run()))
    if "--verify" in sys.argv:
        if res != json.loads(OUT.read_bytes()):
            raise SystemExit("gate: results differ")
        print("gate: replay exact")
    else:
        OUT.write_text(json.dumps(res, indent=1))
        for B, r in res.items():
            for k, v in r.items():
                print(B, k, "%.3f found %.3f" % (v["chosen"], v["found"]), v.get("rejudge_share", ""))

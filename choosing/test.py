"""Fresh test of the selection law on the designers' own data.

python choosing/test.py            -> writes choosing/results.json
python choosing/test.py --verify   -> recomputes and compares

Proposals are frozen (recursive traces); only the judge changes. Every exam
excludes every world or life the judge saw. sigma comes from the 32 training
worlds only. numpy only, about a minute on one core.
"""
import json
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from choosing.law import BANK, HOME, score, pairs, fit_sigma, closed_form  # noqa: E402

OUT = HOME / "choosing/results.json"
TRACES = HOME / "frankenbolt-horizon/recursive"
ARMS = ("recursive", "forget", "one", "shuffle", "uniform")


def sigma_train(tr, k):
    W = len(tr)
    p = []
    for i in range(W):
        des = [(i + j) % W for j in range(k)]
        p.append(pairs(tr[des].mean(0), np.delete(tr, des, 0).mean(0), 15))
    return fit_sigma(np.concatenate(p))


def law_regret(ts, sigma, rng, m=0, extra=0, draws=400):
    """Law: design d = t + sigma z; optionally re-judge the top m on `extra` more worlds."""
    d = ts + sigma * rng.standard_normal((draws, len(ts)))
    if m:
        top = np.argsort(d, 1)[:, :m]
        dd = np.full_like(d, np.inf)
        for r in range(draws):
            again = ts[top[r]] + sigma / np.sqrt(extra) * rng.standard_normal(m)
            dd[r, top[r]] = (d[r, top[r]] + extra * again) / (1 + extra)
        d = dd
    return float(ts[np.argmin(d, 1)].mean() - ts.min())


def rejudge(ts, d1, more, m):
    """Real judge: rank by the design world, re-judge the top m with the mean over design + extra worlds."""
    if not m:
        return int(np.argmin(d1))
    top = np.argsort(d1)[:m]
    both = (d1[top] + more[:, top].sum(0)) / (1 + len(more))
    return int(top[np.argmin(both)])


def motion(rng, s1):
    F = score(np.load(BANK)["fresh"])
    rows = json.loads((TRACES / "motion-traces.json").read_bytes())
    plans = {"baseline": (0, 0), "top3+1": (3, 1), "top3+3": (3, 3), "all13+1": (13, 1)}
    obs = {k: [] for k in plans}
    law = {k: [] for k in plans}
    found = []
    for row in rows:
        f = row["fold"]
        ex = [(f + 1 + j) % 12 for j in range(3)]
        t = np.delete(F, [f] + ex, 0).mean(0)          # exam: 8 worlds nobody judged on
        S = np.array(row["prefix"] + [e["p"] for e in row["recursive"]])
        ts, d1 = t[S], F[f][S]
        found.append(ts.min())
        for k, (m, extra) in plans.items():
            pick = rejudge(ts, d1, F[ex[:extra]][:, S], m)
            obs[k].append(ts[pick] - ts.min())
            if row["draw"] % 4 == 0:
                law[k].append(law_regret(ts, s1, rng, m, extra))
    base_o, base_l = np.mean(obs["baseline"]), np.mean(law["baseline"])
    return dict(found=float(np.mean(found)), sets=len(rows), law_sets=len(law["baseline"]),
                plans={k: dict(observed=float(np.mean(obs[k])), law=float(np.mean(law[k])),
                               observed_ratio=float(np.mean(obs[k]) / base_o),
                               law_ratio=float(np.mean(law[k]) / base_l),
                               lines_better=int(sum(np.mean(np.array(obs[k]).reshape(8, -1), 1) <
                                                    np.mean(np.array(obs["baseline"]).reshape(8, -1), 1) - 1e-12)))
                       for k in plans})


def memory():
    b = np.load(BANK)
    mem, ch = score(b["memory"]), score(b["changed"])
    rows = json.loads((TRACES / "memory-traces.json").read_bytes())
    res = {}
    for arm in ARMS:
        base, fix, found, own = [], [], [], []
        for row in rows:
            i = row["fold"]
            S = np.array(row["prefix"] + [e["p"] for e in row[arm]])
            # the judge's own life, scored with the exam masks it never used
            own.append(ch[i][S][int(np.argmin(mem[i][S]))] - ch[i][S].min())
            for j in range(3):
                if j == i:
                    continue
                k = 3 - i - j
                ts = ch[k][S]                       # exam: the one life neither judge saw
                found.append(ts.min())
                base.append(ts[int(np.argmin(mem[i][S]))] - ts.min())
                # second opinion uses life j's design masks (full + oldest missing), never its exam masks
                fix.append(ts[rejudge(ts, mem[i][S], mem[j][S][None], 3)] - ts.min())
        res[arm] = dict(found=float(np.mean(found)), baseline=float(np.mean(base)),
                        top3_second_life=float(np.mean(fix)), ratio=float(np.mean(fix) / np.mean(base)), cases=len(base),
                        own_life=float(np.mean(own)))
    top8 = np.argsort(ch.mean(0))[:8]
    # menu ceiling with one life judging all 20 recipes vs two lives
    one = [ch[3 - i - j][int(np.argmin(mem[i]))] - ch[3 - i - j].min() for i in range(3) for j in range(3) if i != j]
    two = [ch[3 - i - j][int(np.argmin(mem[i] + mem[j]))] - ch[3 - i - j].min() for i in range(3) for j in range(3) if i != j]
    res["whole_menu"] = dict(one_life=float(np.mean(one)), two_lives=float(np.mean(two)),
                             own_best=[int(np.argmin(c)) for c in ch], judge_pick=[int(np.argmin(m)) for m in mem],
                             top8_between_lives=[float(np.corrcoef(ch[a][top8], ch[c][top8])[0, 1]) for a, c in ((0, 1), (0, 2), (1, 2))],
                             top8_within_life=[float(np.corrcoef(mem[a][top8], ch[a][top8])[0, 1]) for a in range(3)])
    return res


def budget(rng, s1, reps=2000):
    """Uniform search, 12 world-evaluations per decision, on fresh worlds."""
    F = score(np.load(BANK)["fresh"])
    N = F.shape[1]
    policies = {"12x1": (12, 1, 0), "10x1+top2": (10, 1, 2), "8x1+top4": (8, 1, 4),
                "6x2": (6, 2, 0), "4x3": (4, 3, 0), "3x4": (3, 4, 0)}
    tr = score(np.load(BANK)["train"])
    truth = tr.mean(0)
    out = {}
    for name, (n, k, two) in policies.items():
        chosen, found, law = [], [], []
        for r in range(reps):
            f = r % 12
            judge = [(f + j) % 12 for j in range(max(k, 2 if two else 1))]
            t = np.delete(F, judge, 0).mean(0)
            S = rng.choice(N, n, replace=False)
            if two:
                pick = rejudge(t[S], F[f][S], F[judge[1:]][:, S], two)
            else:
                pick = int(np.argmin(F[judge[:k]][:, S].mean(0)))
            chosen.append(t[S][pick])
            found.append(t[S].min())
            # law on the training menu, same policy
            Sl = rng.choice(N, n, replace=False)
            ts = truth[Sl]
            d = ts + s1 / np.sqrt(k) * rng.standard_normal(n)
            if two:
                top = np.argsort(d)[:two]
                dd = np.full(n, np.inf)
                dd[top] = (d[top] + ts[top] + s1 * rng.standard_normal(two)) / 2
                d = dd
            law.append(ts[np.argmin(d)])
        out[name] = dict(chosen=float(np.mean(chosen)), found=float(np.mean(found)),
                         regret=float(np.mean(chosen) - np.mean(found)), law_chosen=float(np.mean(law)))
    return out


def run():
    rng = np.random.default_rng(20261216)
    tr = score(np.load(BANK)["train"])
    sig = {k: sigma_train(tr, k) for k in (1, 2, 4, 8)}
    s1 = sig[1]
    return dict(sigma_train=sig, closed_form={str(t): closed_form(t, s1, 13) for t in (0.5, 1.0, 2.0, 5.0)},
                motion=motion(rng, s1), memory=memory(), budget=budget(rng, s1))


if __name__ == "__main__":
    res = json.loads(json.dumps(run()))
    if "--verify" in sys.argv:
        if res != json.loads(OUT.read_bytes()):
            raise SystemExit("choosing: results differ")
        print("choosing: replay exact")
    else:
        OUT.write_text(json.dumps(res, indent=1))
        print(json.dumps(res, indent=1))

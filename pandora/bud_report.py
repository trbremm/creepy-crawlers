"""Descriptive family bootstrap. No scores feed into an animal."""

from .bud_probes import *


def contrast(a, b):
    v = a - b
    ids = np.random.default_rng(6928).integers(0, len(v), (10000, len(v)))
    return dict(
        mean=float(v.mean()),
        interval=np.quantile(v[ids].mean(1), [0.025, 0.975]).tolist(),
        positive=int((v > 0).sum()),
    )


def summary(path):
    out = dict(
        delay_ticks=DELAYS, unit="mm/s of requested speed", generations=[], screens=[]
    )
    for folder in [path, path / "sensitivity"]:
        r = {}
        for k in ["count", "denied", "peak", "lengths", "parents", "jammed"]:
            r[k] = np.concatenate(
                [np.load(folder / f"screen-{j}.npz")[k] for j in [0, 1]]
            )
        out["screens"].append(
            dict(
                threshold=read(folder / "screen.json")["threshold"],
                max_pressure=float(r["peak"].max()),
                mean_buds=r["count"].reshape(-1, 4).mean(0).tolist(),
                caps=int((r["count"] == 64).sum()),
                refusals=int(r["denied"].sum()),
                nested=int((r["parents"] >= 107).sum()),
                jammed=int(r["jammed"].sum()),
                mean_letters=r["lengths"].sum(1).reshape(-1, 4).mean(0).tolist(),
            )
        )
    for g in range(4):
        with np.load(path / f"probe-{g}.npz") as data:
            names = data["names"].tolist()
            a = data["intact"].mean(0)
            m = a.mean(-1)
            live = m[DELAYS.index(16)].T
            both = live[names.index("both")]
            rec = dict(
                names=names,
                by_history=a.mean(1).tolist(),
                intact=m.mean(1).tolist(),
                compare_with_both={k: contrast(both, v) for k, v in zip(names, live)},
                both_over_cut=contrast(
                    both, data["ablated"][:, 5, :, names.index("both")].mean((0, 2))
                ),
                correct_twins=(a > 0).all(-1).sum(1).tolist(),
                motor_continuous=data["continuous"].mean((0, 2, 4)).tolist(),
                ablated=data["ablated"].mean((0, 2, 4)).tolist(),
                strain_distance=data["intact_state"]
                .reshape(-1, len(DELAYS), FAMILIES, len(names), 2)
                .mean((0, 2, 4))
                .tolist(),
            )
        with np.load(path / f"lifetime-{g}.npz") as s:
            rec.update(
                buds=s["count"].reshape(-1, len(names), 2).mean((0, 2)).tolist(),
                nested=int((s["parents"] >= 107).sum()),
                denied=int(s["denied"].sum()),
                letters=s["lengths"]
                .sum(1)
                .reshape(-1, len(names), 2)
                .mean((0, 2))
                .tolist(),
            )
        out["generations"].append(rec)
        print(g, rec["compare_with_both"], rec["both_over_cut"], flush=True)
    with np.load(path / "sweep.npz") as d:
        counts = d["count"].reshape(-1, 4)
        out["sweep"] = dict(
            thresholds=d["thresholds"].tolist(),
            mean=counts.mean(0).tolist(),
            range=[counts.min(0).tolist(), counts.max(0).tolist()],
        )
    with np.load(path / "intermediate" / "probe-0.npz") as d:
        mid = d["intact"][:, 5].mean((0, 3))
        counts = np.load(path / "intermediate" / "lifetime-0.npz")["count"].reshape(
            16, -1, 2
        )
        out["intermediate"] = dict(
            names=d["names"].tolist(),
            mean_nodes=counts.mean((0, 2)).tolist(),
            delay_16=mid.mean(0).tolist(),
            both_vs_fixed=contrast(mid[:, 3], mid[:, 0]),
        )
    save(path / "summary.json", out)
    return out


if __name__ == "__main__":
    import sys

    summary(Path(sys.argv[1]))

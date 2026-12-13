"""Outside-in replay. Units are skin spacings. Positive goes around the ring."""
import numpy as np

N = 48
CELLS = 192
KEEP = 4


def wrap(d):
    return (d + N / 2) % N - N / 2


def skin(x, taps):
    # Unit foundation springs plus unit springs joining neighbouring patches.
    eye = np.eye(N)
    stiffness = 3 * eye - np.roll(eye, 1, 0) - np.roll(eye, -1, 0)
    # Share force and sample displacement by linear interpolation on the ring.
    def basis(points):
        return np.maximum(0, 1 - abs(wrap(points[:, None] - np.arange(N))))
    return np.linalg.solve(stiffness, basis(taps).T).T @ basis(x).T


def trial(seed):
    rng = np.random.default_rng(seed)
    x = rng.uniform(0, N, CELLS)
    distance = abs(wrap(x[:, None] - x))
    neighbours = distance.argsort(axis=1)[:, 1:17]
    rows = np.arange(CELLS)[:, None]
    bins = np.floor(distance[rows, neighbours] * 2)
    frames = skin(x, np.arange(N))
    taps = np.arange(N) + .5
    initial = skin(x, taps)
    offset = wrap(x - taps[:, None])

    def prune(movie, lag):
        # Rows receive, columns send. Round away summation-order noise.
        score = movie.T @ np.roll(movie, lag, axis=0)
        rank = np.argsort(-score[rows, neighbours].round(12), axis=1, kind="stable")
        return rank[:, :KEEP]

    def shuffle(chosen):
        # Permute candidate slots separately in each receiver's distance bins.
        order = np.lexsort((rng.random(bins.shape), bins), axis=1)
        return order[rows, chosen]

    def shift(graph, pool=None):
        # A new tap followed by one synchronous hop with no external drive.
        response = (initial[:, graph] if pool is None else pool).mean(axis=2)
        def centre(a):
            return (a * offset).sum(axis=1) / a.sum(axis=1)
        return centre(response) - centre(initial)

    same = prune(frames, 0)
    assert np.array_equal(same, prune(frames[::-1], 0))
    plus, minus = [prune(m, 1) for m in (frames, frames[::-1])]
    graphs = dict(intact=neighbours, nearest=neighbours[:, :KEEP],
                  random=neighbours[rows, rng.random(bins.shape).argsort(axis=1)[:, :KEEP]])
    for name, slots in dict(same=same, plus=plus, minus=minus,
                            null_plus=shuffle(plus), null_minus=shuffle(minus)).items():
        graphs[name] = neighbours[rows, slots]
        if name.startswith("null"):
            original = plus if name == "null_plus" else minus
            assert np.array_equal(bins[rows, slots], bins[rows, original])
    result = {name: shift(graph) for name, graph in graphs.items()}
    sides = np.sign(wrap(x[neighbours] - x[:, None]))
    stats = []
    for name, slots in (("plus", plus), ("minus", minus)):
        mask = bins[:, None, :] == bins[rows, slots][:, :, None]
        counts = mask.sum(axis=2)
        one_side = abs((mask * sides[:, None, :]).sum(axis=2)) == counts
        stats.append([np.sum(counts == 1), one_side.sum(), counts.size])
        pool = np.einsum("tri,rki->trk", initial[:, neighbours], mask) / counts
        result["bin_" + name] = shift(None, pool)
    return result, np.sum(stats, axis=0)


if __name__ == "__main__":
    runs, stats = zip(*(trial(i) for i in range(12)))
    print("seed", *runs[0], "paired_taps")
    for seed, run in enumerate(runs):
        print(seed, *(f"{a.mean():+.4f}" for a in run.values()),
              sum((run["plus"] > 0) & (run["minus"] < 0)))
    for key in runs[0]:
        print(key, f"{np.mean([r[key] for r in runs]):+.5f}")
    for prefix in ("", "null_", "bin_"):
        print(prefix + "paired layouts", sum(r[prefix+"plus"].mean() > 0 >
                                            r[prefix+"minus"].mean() for r in runs))
    print("singleton, one side, total slots", np.sum(stats, axis=0))
    excess = [(r["plus"] - r["minus"] - r["bin_plus"] + r["bin_minus"]).mean()
              for r in runs]
    print("paired excess min/mean/max", min(excess), np.mean(excess), max(excess))
    print("seed 0 tap 0.5", {k: round(float(v[0]), 4) for k, v in runs[0].items()})

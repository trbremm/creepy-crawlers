"""Binary transmission gratings. Run with Python + NumPy for a JSON replay."""
import json
import numpy as np

N = 16
SIZE = 64 * 65 * N  # every stripe edge lands exactly on a sample boundary
A, B = np.indices((N, N)).reshape(2, -1)


def sheets(cycles, width):
    period = SIZE // cycles
    x = np.arange(SIZE)
    return (x + np.arange(N)[:, None] * (period // N)) % period < width * period // N


def features(width):
    left, right = sheets(64, width), sheets(65, width)
    product, addition = [], []
    for a, b in zip(A, B):
        product.append((left[a] & right[b]).reshape(N, -1).sum(axis=1))
        addition.append((left[a].astype(int) + right[b]).reshape(N, -1).sum(axis=1))
    bins = np.array(product)
    return dict(overlap=bins, addition=np.array(addition), total=bins.sum(axis=1, keepdims=True))


def fit_test(x, labels, train):
    # Integer scaling retains exact ties. Both class centroids have denominator d.
    yes, no = train[labels[train]], train[~labels[train]]
    pos = x[yes].sum(axis=0) * len(no)
    neg = x[no].sum(axis=0) * len(yes)
    d = len(no) * len(yes)
    mask = pos - neg
    threshold = int((pos + neg) @ mask)
    score = 2 * d * (x @ mask) - threshold
    test = np.ones(len(x), bool)
    test[train] = False
    correct = (score > 0) == labels
    misses = np.flatnonzero(test & ~correct)
    rates = [correct[test & group].mean() for group in (labels, ~labels)]
    return dict(mask=mask.tolist(), scale=2*d, threshold=threshold,
                balanced=float(np.mean(rates)), sensitivity=float(rates[0]),
                specificity=float(rates[1]), errors=len(misses), ties=int(sum(test & (score == 0))),
                first_miss=list(map(int, divmod(int(misses[0]), N))) if len(misses) else None)


def run():
    report = {}
    for width in (8, 4):
        fields = features(width)
        grid = fields["overlap"].reshape(N, N, N)
        opposite_sum = grid + np.roll(grid, 8, axis=1)
        rows = []
        for seed in (11, 29, 47):
            a = np.random.default_rng(seed).integers(N, size=N)
            train = a*N + (a + np.arange(N)) % N
            for name, period, center in (("single", 16, 0), ("double", 8, 0), ("shift", 8, 2)):
                labels = (B - A - center + 1) % period < 3
                rows.append(dict(seed=seed, task=name, train=train.tolist(),
                                 **{k: fit_test(x, labels, train) for k, x in fields.items()}))
        report[width] = dict(opposite_sum_range=[int(opposite_sum.min()), int(opposite_sum.max())],
                             examples={i: grid[0, i].tolist() for i in (0, 2, 8, 10)}, rows=rows)
    return report


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))

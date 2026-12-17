"""Run python -m erasure.rest.school to refit the frozen comparator readout."""
import json
from pathlib import Path
import numpy as np
from erasure.fatigue.live import ch


HERE = Path(__file__).resolve().parent
PART = "compare_g4_avg_s2"
DENSITIES = (.5, 1, 2, 3)


def examples(teacher=ch.Latch):
    """Query two independent histories. The school sees only fatigue and held."""
    low, high = np.zeros(2), np.ones(2)
    for _ in range(32):
        x = (low + high) / 2
        t = teacher(2)
        prev = t.step(np.array([0., 1.]))
        y = t.step(x)
        yield prev, x, y
        low = np.where(y == 0, x, low)
        high = np.where(y == 1, x, high)


def fit(rows):
    prev, x, y = np.array(list(rows)).transpose(1, 0, 2).reshape(3, -1)
    levels = []
    for state in (0, 1):
        a = x[(prev == state) & (y == 0)].max()
        b = x[(prev == state) & (y == 1)].min()
        if a >= b:
            raise ValueError("contradictory rest labels")
        levels.append(float(np.float32((a + b) / 2)))

    # Minimum positive gain saturating every correctly directed write.
    # Record unresolved examples separately. No finite gain fixes them.
    writes = y != prev
    ref = np.take(levels, prev[writes].astype(int))
    target = y[writes] - prev[writes]
    margins = []
    for density in DENSITIES:
        rng = np.random.default_rng(451 + int(10 * density))
        c = ch.FeedbackLatch(len(ref), density, rng, PART, (*levels, 1.))
        margins.append(c.contrast(x[writes], ref) * target)
    margins = np.array(margins)
    gain = float(np.ceil(1 / margins[margins > 0].min()))
    return dict(part=PART, on=levels[0], off=levels[1], gain=gain,
                labels=len(y), write_probes=margins.size,
                unresolved=int((margins <= 0).sum()))


if __name__ == "__main__":
    ch.torch.set_num_threads(1)
    result = fit(examples())
    print(result)
    (HERE/"readout.json").write_text(json.dumps(result, indent=2)+"\n", encoding="utf8")

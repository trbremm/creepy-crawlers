"""Run python -m erasure.rest.probe to inspect the precision boundary."""
import json
import numpy as np
from .school import ch, DENSITIES, HERE, PART


def probe(m):
    # Test the first 32 representable float32 inputs outside each learned
    # crossing, independent of the school's dyadic bisection schedule.
    old = ch.Latch(64)
    prev = np.repeat([0., 1.], 32)
    old.step(prev)
    x = []
    for boundary, direction in ((ch.LATCH_ON, 1.), (ch.LATCH_OFF, 0.)):
        value = np.float32(boundary)
        for _ in range(32):
            value = np.nextafter(value, np.float32(direction))
            x.append(float(value))
    x = np.array(x)
    expected = old.step(x)
    row = {}
    for kind in (ch.DEFAULT_LATCH, "feedback:" + PART):
        rng = np.random.default_rng(451 + int(m * 10))
        c = ch.make_latch(kind, len(x), m, rng)
        np.testing.assert_array_equal(c.step(prev), prev)
        actual = c.step(x)
        row[kind] = dict(errors=int(np.count_nonzero(actual != expected)),
                         set=actual[:32].tolist(), release=actual[32:].tolist())
    return row


if __name__ == "__main__":
    ch.torch.set_num_threads(1)
    result = {str(m): probe(m) for m in DENSITIES}
    for m, row in result.items():
        print(m, {k:v["errors"] for k,v in row.items()})
    (HERE/"probe.json").write_text(json.dumps(result, indent=1)+"\n", encoding="utf8")

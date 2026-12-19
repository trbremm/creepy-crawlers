"""Run python -m pandora.chorus_replay_603 from the project root."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

TOL = 1e-6
ARMS = ("fixed", "homeo_slow", "homeo_fast")


def matches(a, b):
    """One-to-one matching of complex pairs at the original component tolerance."""
    if len(a) != len(b):
        return False
    owner = {}

    def assign(i, seen):
        for j, pair in enumerate(b):
            if j in seen or any(abs(u-v) > TOL for u, v in zip(a[i], pair, strict=True)):
                continue
            seen.add(j)
            if j not in owner or assign(owner[j], seen):
                owner[j] = i
                return True
        return False

    return all(assign(i, set()) for i in range(len(a)))


def capture(path):
    import numpy as np
    from pandora import chorus
    from volumes import chorus as vol
    from unittest.mock import patch

    data = {"v3": np._core._multiarray_umath.__cpu_features__["X86_V3"]}
    run = vol.run

    def trace(board, arm, stream, ticks, **kw):
        key = f"{arm}_{stream}"
        for name in ("idx", "w", "bias", "inp", "readout"):
            data[key + name] = board[name]
        kw["snapshots"] = (*range(8), *kw.get("snapshots", ()))
        out = run(board, arm, stream, ticks, **kw)
        for name in ("x", "g"):
            data[key + name] = np.stack([out["shots"][t][name] for t in range(8)])
        data[key + "states"] = out["states"]
        return out

    with patch.object(vol, "run", trace):
        for arm in ARMS:
            data[arm] = json.dumps(chorus.one((1000, 1, arm, 1.0, 0.0)))
    np.savez(path, **data)


def audit(native, other):
    import numpy as np
    print("numpy", np.__version__, "X86_V3", native["v3"], other["v3"])
    old = json.loads(Path("chorus-criticality/select.json").read_bytes())
    for arm in ARMS:
        ref, = (r for r in old if (r["points"], r["seed"], r["arm"], r["centre"], r["spread"])
                == (1000, 1, arm, 1.0, 0.0))
        rows = [ref, json.loads(str(native[arm])), json.loads(str(other[arm]))]
        print(arm, "archive/native/disabled", [r["windows"]["quiet_early"]["memory"] for r in rows])
        for light in ("quiet", "loud"):
            a, b = [r["jacobian"][light]["top"] for r in rows[:2]]
            print(light, "ordered/multiset", bool(np.allclose(a, b, atol=TOL, rtol=0)), matches(a, b))
        for stream in (1, 2):
            key = f"{arm}_{stream}"
            print(key, "unequal board fields", [name for name in ("idx", "w", "bias", "inp", "readout")
                                               if not np.array_equal(native[key+name], other[key+name])])
            for name in ("x", "g", "states"):
                a, b = native[key+name], other[key+name]
                delta = np.max(np.abs(a-b), axis=1)
                print(name, "first unequal/over tol", *(next(iter(np.flatnonzero(delta > t)), None)
                                                        for t in (0, TOL)), "max", float(delta.max()))


if __name__ == "__main__":
    if len(sys.argv) > 1:
        capture(sys.argv[1])
    else:
        import numpy as np
        a, b = [1, 2], [1, -2]
        assert matches([a, b, a], [b, a, a])
        assert not matches([a, b, a], [b, a, b])
        assert not matches([a], [b])
        with tempfile.TemporaryDirectory() as folder:
            paths = [Path(folder) / name for name in ("native.npz", "disabled.npz")]
            for path, disabled in zip(paths, ("", "X86_V3")):
                env = dict(os.environ, NPY_DISABLE_CPU_FEATURES=disabled,
                           OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
                subprocess.run([sys.executable, "-B", "-m", "pandora.chorus_replay_603", path],
                               env=env, check=True)
            with np.load(paths[0]) as native, np.load(paths[1]) as other:
                audit(native, other)

"""Second BrownianMotion panel. Run once in a new directory."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import sys
from .brownian import draw, save, trial


def main(out):
    out.mkdir()
    samples = [dict(t=i/10, light=20, velocity=[.05 if 20 <= i < 40 else 0,
                                               .05 if 160 <= i < 180 else 0])
               for i in range(300)]
    save(out / "inputs.json.gz", dict(goal="Go another run, larger", samples=samples))

    def case(seed):
        try:
            return trial(out, seed, samples)
        except Exception as exc:
            print(seed, exc, file=sys.stderr)
            return dict(seed=seed, genome=draw(seed), error=type(exc).__name__)

    failed = False
    with ThreadPoolExecutor(3) as pool, (out / "panel.jsonl").open("x", newline="\n") as f:
        for result in pool.map(case, [None, *range(1801, 1921)]):
            print(json.dumps(result, allow_nan=False), file=f, flush=True)
            failed |= "error" in result
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main(Path(sys.argv[1]))

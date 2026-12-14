"""Cross-check scalar composition with the three existing radial hive selectors."""
from itertools import product
from pathlib import Path
import sys

from .relations import artifacts, indexed, RAILS


def main():
    root = Path(__file__).resolve().parents[1]
    sys.path[:0] = [str(root/"agent_shelf/information"), str(root/"library")]
    import branch
    import lib

    rows = [dict(a=a,b=b) for a,b in product([False,True],repeat=2)]
    expected = {}
    for pair in product(RAILS,repeat=2):
        payload = artifacts.build(indexed(*pair))["payload"]
        expected[pair] = [int(o["answer"]) for o in artifacts.stream(payload,rows)]
    for seed in branch.SEEDS:
        weights = lib.load(f"hive_branch_s{seed}")
        route = branch.volume({k:v.numpy().astype(float) for k,v in weights.items()},
                              branch.deployment())

        def apply(bit, rails):
            return route(bit, [rails[0]], [rails[1]])[0]

        errors, fixed = [], set()
        for (lo,hi), answers in expected.items():
            pinned = []
            for row, y in zip(rows,answers):
                options = (apply(row["a"],RAILS[lo]), apply(row["a"],RAILS[hi]))
                value = apply(row["b"],options)
                if value != y:
                    errors.append((lo,hi,row,y,value))
                pinned.append(apply(False,options))
            fixed.add(tuple(pinned))
        print(seed, 64-len(errors), "/ 64", "pinned tables", len(fixed), "first error", errors[:1])
        assert not errors and len(fixed)==4


if __name__ == "__main__":
    main()

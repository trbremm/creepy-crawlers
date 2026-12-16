"""Replay a full depletion sweep. The first channel uses the standard startup."""
from reserve import Counter, selection, np, json, sys, Path


def sweep(placements=(43, 61, 97)):
    rows = []
    for seed in range(1, 4):
        for density in (.5, 1, 2, 3):
            for placement in (placements[:1] if density == 1 else placements):
                c = Counter(2, ns=16, seed=placement, part=f"twoway_s{seed}",
                            m=density, start=1.0)
                for _ in range(2):
                    c.tick(np.ones(2, bool), np.array([False, True]))
                readings = []
                for n in range(16, -1, -1):
                    pair = c.level().tolist()
                    readings.append(dict(n=n, levels=pair,
                                         errors=[selection(v) != selection(n/16) for v in pair]))
                    if n:
                        c.tick(np.zeros(2, bool), np.ones(2, bool))
                rows.append(dict(seed=seed, density=density, placement=placement, readings=readings))
    return rows


if __name__ == "__main__":
    results = sweep((101, 127, 173)) if "--fresh" in sys.argv else sweep()
    with Path(sys.argv[1]).open("x") as f:
        json.dump(results, f, indent=1)
    for m in (.5, 1, 2, 3):
        pairs = [p for r in results if r["density"] == m for p in r["readings"]]
        errors = np.array([p["errors"] for p in pairs])
        print(m, len(errors), errors.sum(0), "introduced", sum(~errors[:, 0] & errors[:, 1]))
        normalized = [selection(p["levels"][0]/r["readings"][0]["levels"][0]) != selection(p["n"]/16)
                      for r in results if r["density"] == m for p in r["readings"]]
        print("normalized errors", sum(normalized))
        if m == 1:
            print([p for p in pairs if p["n"] in (8, 9)])

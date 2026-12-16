"""School an accepted-action hold and test it separately from delayed relief."""

from datetime import datetime, timezone
from itertools import product
import json

import numpy as np

from school_reflex_parts import HERE, SEEDS, act_list, categorical, design, school, simulate


def completion(seed):
    rng = np.random.default_rng(seed)
    examples = list(product(range(4), range(2), range(2), (-1, 0, 1))) * 8
    rng.shuffle(examples)
    features, labels = [], []
    for state, present, accepted, drive in examples:
        previous_present = bool(state % 2)
        previously_done = bool(state // 2)
        fresh = present and not previous_present
        done = accepted or (previously_done and not fresh)
        output = 0 if done else drive
        new_state = 2 * done + present
        features.append(state * 12 + 6 * present + 3 * accepted + drive + 1)
        labels.append(new_state * 3 + output + 1)
    return [[value // 3, value % 3 - 1] for value in categorical(features, labels, 48)]


def main():
    spec = json.loads((HERE / "reflex_graph.json").read_text())
    world_seeds = (411, 419, 431)
    fixtures = [dict(case, world_seed=seed) for seed in world_seeds for case in design(seed, False)]
    models = []
    for seed in SEEDS:
        part = school(seed, spec)
        ref_commands, reference, _ = simulate(part, fixtures)
        part["completion"] = completion(seed)
        disconnected_commands, disconnected, _ = simulate(part, fixtures, acceptance=False)
        np.testing.assert_array_equal(disconnected_commands, ref_commands)
        np.testing.assert_array_equal(disconnected, reference)
        commands, realized, charge = simulate(part, fixtures)
        rows = []
        for i, case in enumerate(fixtures):
            rows.append(dict(
                **{k: v for k, v in case.items() if k not in ("stimulus", "enable")},
                exact_attempts=act_list(ref_commands[:, i]), exact_realized=act_list(reference[:, i]),
                attempts=act_list(commands[:, i]), realized=act_list(realized[:, i]), charge=charge[:, i].tolist(),
            ))
        def measures(kind):
            group = [r for r in rows if r["kind"] == kind]
            expected = {"silence": 0, "clear": 1, "blocked": 1, "two": 2, "compact": 1, "spaced": 1}[kind]
            directions = lambda r, k: [a[1] for a in r[k]]
            return dict(
                total=len(group),
                expected_nominal=expected,
                exact_nominal=sum(directions(r, "exact_realized") == [r["sign"]] * expected for r in group),
                learned_nominal=sum(directions(r, "realized") == [r["sign"]] * expected for r in group),
                exact_wrong=sum(sum(a[1] != r["sign"] for a in r["exact_realized"]) for r in group),
                learned_wrong=sum(sum(a[1] != r["sign"] for a in r["realized"]) for r in group),
            )
        summary = {k: measures(k) for k in ("silence", "clear", "blocked", "two", "compact", "spaced")}
        passed = all(summary[k]["learned_nominal"] == summary[k]["total"] for k in ("silence", "clear", "blocked", "two"))
        models.append(dict(seed=seed, part=part, passed=passed, disconnected_exact=len(rows), summary=summary, rows=rows))
        print(seed, passed, json.dumps(summary), flush=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    path = HERE / "results" / f"local_reflex_acceptance_{stamp}.json"
    with path.open("x", encoding="utf-8") as file:
        json.dump({"world_seeds": world_seeds, "models": models}, file, separators=(",", ":"), allow_nan=False)
        file.write("\n")
    print(path)


if __name__ == "__main__":
    main()

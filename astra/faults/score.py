"""Audit every intervention and repair against the frozen circuits."""
from collections import Counter
import json
from .bench import HERE, generate, lane, packet, probe, run

MODES = ("none", "aligned", "stale")
BASIS = [[int(j == k) for j in range(4)] for k in range(4)]


def possible(c, probes):
    # A hypothetical inversion on any lane must explain the terminal symptom
    # and every measured boundary. Enumerate even off-path errors.
    healthy = run(c, None)
    observed = run(c, c["fault"])[-1]
    result = []
    for stage in range(1, 11):
        for k in range(1, 5):
            trace = run(c, None, (stage, k))
            if trace[-1] != observed:
                continue
            if all(p["observed"] == trace[p["stage"]-1:p["stage"]+1] and
                   p["expected"] == healthy[p["stage"]-1:p["stage"]+1] for p in probes):
                result.append([stage, k])
    return result


def assess(c, probes, answer, mode):
    assert len(probes) <= 3
    assert all(1 <= p["stage"] <= 10 and p == probe(c, p["stage"]) for p in probes)
    stage, k = answer
    assert (1 <= stage <= 10 and 1 <= k <= 4) or answer == [0, 0]
    repair = answer if stage else None
    tests = [(run(c, c["fault"], repair, x), run(c, None, inputs=x)) for x in BASIS]
    fixed = all(a == b for a, b in tests)
    terminal = all(a[-1] == b[-1] for a, b in tests)
    truth = [c["fault"], lane(c, c["fault"])]
    assert fixed == (truth == answer)
    candidates = possible(c, probes)
    assert truth in candidates
    unique = candidates == [answer]
    old = [c["previous"], lane(c, c["previous"])]
    stale = mode == "stale"
    # With unobserved wiring, an inferred internal stage's output lane
    # is readable only at that boundary, its successor input or the end.
    visible = stage == 10 or any(p["stage"] in (stage, stage+1) for p in probes)
    return dict(correct=int(fixed), inspections=len(probes), fast=int(fixed and len(probes)<=1),
                supported=int(unique), visible=int(unique and visible),
                rejected=int(stale and old not in candidates),
                overturned=int(stale and old not in candidates and unique),
                repeated=int(stale and answer == old), masked=int(terminal and not fixed),
                abstained=int(not stage))


def audit():
    cases = generate()
    totals = {m: Counter() for m in MODES}
    rows = []
    for r in range(3):
        folder = HERE / "records" / str(r+1)
        assert json.loads((folder/"packet.json").read_text()) == packet(cases, r)
        history = {name: [] for name in cases}
        answers = {}
        for line in (folder/"events.jsonl").read_text().splitlines():
            e = json.loads(line)
            name = e.pop("case")
            assert name in cases and name not in answers
            if "answer" in e:
                answers[name] = e["answer"]
            else:
                assert not answers
                history[name].append(e)
        for i, (name, c) in enumerate(cases.items()):
            mode = MODES[(i+r) % 3]
            answer = answers.get(name, [0,0])
            probes = history[name]
            metrics = assess(c, probes, answer, mode)
            totals[mode].update(metrics)
            rows.append(dict(reader=r+1, case=name, mode=mode,
                             stages=[p["stage"] for p in probes], answer=answer,
                             truth=[c["fault"], lane(c,c["fault"])], **metrics))
    return totals, rows


if __name__ == "__main__":
    totals, rows = audit()
    print(json.dumps(totals, indent=2))
    for reader in range(1,4):
        for mode in MODES:
            subset = [row for row in rows if row["reader"] == reader and row["mode"] == mode]
            print(reader, mode, {k:sum(row[k] for row in subset)
                                 for k in ("correct","inspections","overturned","visible")})

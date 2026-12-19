"""#810 external examiner. From repository root run python -B audit_810.py."""
from collections import Counter
import json
import random

from pandora.selective import LAB, SEEDS, cue, history, worker


def fixtures(seed, reverse):
    rng = random.Random(810134100 + seed)
    for n in (10, 14, 21):
        stream, labels = history(rng, n, repeated=True)
        order = list(range(n))
        rng.shuffle(order)
        for side in (0, 1):
            ranks = [j for j in order if labels[j][2] != side]
            if not ranks:
                continue
            # Packed observation has the two resulting bits followed by side.
            bits = stream[-1] >> 1
            extra = ((bits ^ (2 >> side)) << 1) | side
            current = [cue(rng, j, reverse) for j in ranks]
            shifted = [cue(rng, j + 1, reverse) for j in ranks]
            baseline = dict(stream=stream, extra=extra, cues=current, shifted=shifted)
            # Present the appended stream afresh to cut drive on shifted queries.
            # Only pre-extra probes of this second trial are scored.
            probes = shifted + current + [""]
            control = dict(stream=stream + [extra], extra=extra, cues=probes,
                           shifted=[c + ("B" if reverse else "A") for c in probes])
            newest = [bits >> 1, bits & 1, side]
            yield baseline, control, ranks, labels, newest


def score(seed, dialect):
    name = f"{seed}-{dialect}"
    state = json.loads((LAB / f"{name}.json").read_bytes())
    rows = list(fixtures(seed, dialect == "BA"))
    trials = [trial for row in rows for trial in row[:2]]
    results = worker(state["gene"], saved=state, trials=trials)
    counts, misses = Counter(), []
    for row, before, post in zip(rows, results[::2], results[1::2], strict=True):
        _, _, ranks, labels, newest = row
        m = len(ranks)
        assert post["answers"][-1] == newest
        counts.update(branches=1, stable=int(before["intact"] and post["intact"]))
        for i, j in enumerate(ranks):
            target = labels[j]
            stale_target = newest if j == 0 else labels[j-1]
            assert target[2] != newest[2]
            stale = post["answers"][m+i]
            passed = (before["intact"] and post["intact"] and
                      all(before[k][i] == target for k in ("answers", "after", "untouched", "resumed"))
                      and post["answers"][i] == target)
            if not passed:
                misses.append([len(labels), j])
            counts.update(queries=1, joint=int(passed), stale=int(stale == target),
                          adjacent_equal=int(target == stale_target),
                          stale_expected=int(stale == stale_target),
                          pre_disconnect=int(before["disconnected"][i] == target),
                          post_disconnect=int(post["disconnected"][i] == target),
                          post_newest=int(post["disconnected"][i] == newest),
                          swapped=int(before["swapped"][i] == target),
                          shifted_swap=int(post["swapped"][i] == target),
                          cut_null=int(before["cut"][i] == post["cut"][i] == [None]*3))
    assert counts["queries"] == 45
    return dict(name=name, hop=state["reader"]["hop"], counts=dict(counts), misses=misses)


if __name__ == "__main__":
    records = [score(seed, d) for seed in SEEDS for d in ("AB", "BA")]
    totals = Counter()
    for r in records:
        totals.update(r["counts"])
    print(json.dumps(dict(totals=dict(totals), records=records), indent=2))

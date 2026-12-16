"""Reference evaluation only. Run python -m babel_listener.check from the project root."""
from fractions import Fraction
import json
import subprocess
import sys

from .listen import FILE


def judge():
    if not __debug__:
        raise RuntimeError("Enable assertions for the replay")
    # Freeze all observations in a separate process before loading the oracle.
    data = json.loads(subprocess.check_output([sys.executable, "-S", "-m", "babel_listener.replay"]))
    from .build import build
    from babel_price.study import gate_table, plan, PAIR, ORGANS, MISS

    assert json.loads(FILE.read_text()) == build()
    gate = gate_table()
    rows = data["rows"]
    assert rows["intact"] == rows["restored"]
    assert len(set(tuple(r[:3]) for r in rows["intact"])) == len(rows["intact"]) == 128
    report = dict(steps=data["steps"], decisions={}, method="history, seed_1, door, buy, choice")
    for mode, observations in rows.items():
        losses = {q: Fraction(0) for q in (4, 5, 6)}
        mismatches = []
        fees = set()
        majority = set()
        for word, seed, door, buy, choice in observations:
            h = tuple(map(int, word))
            default, paid, purchase = plan(1, h, 1, gate)
            assert buy == purchase
            if int(sum(h) >= 3) != purchase:
                majority.add(word)
            if plan(1, h, 2, gate)[2] != purchase:
                fees.add(word)
            pulse = ORGANS[PAIR[seed]][door]
            ideal = ORGANS[paid[seed] if purchase else default][pulse]
            if ideal != choice:
                mismatches.append([word, seed, door, buy, choice, ideal])
            mass = Fraction(3**sum(h) * 2**(5-sum(h)), 5**5)
            for q in losses:
                losses[q] += mass * Fraction(q if door else 10-q, 20) * (buy + MISS*(choice != door))
        assert majority == {"11111"}
        assert len(fees) == 15 and all(w.count("1") in (3, 4) for w in fees)
        assert sum(r[3] for r in observations) == 60
        report["majority_error"] = sorted(majority)
        report["fee_2_buy_disagreements"] = sorted(fees)
        report["decisions"][mode] = dict(choices_changed=len(mismatches),
            first_change_with_expected=mismatches[:1], purchases=sum(r[3] for r in observations),
            loss_from_6={str(q): float(v) for q, v in losses.items()})
    assert [report["decisions"][m]["choices_changed"] for m in rows] == [30, 60, 0, 0]
    assert report["decisions"]["intact"]["loss_from_6"] == {"4":6.47744, "5":6.0448, "6":5.61216}
    report["examples"] = [r for r in rows["intact"] if r[0] in ("00000", "00111", "01111", "11111")]
    return report


if __name__ == "__main__":
    print(json.dumps(judge(), indent=2))

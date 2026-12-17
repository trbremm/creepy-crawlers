"""Audit packet reconstruction and total the recorded human-readable judgements."""
import json
from pathlib import Path
import re
from .decision import build, MODES

TRIAL = Path(__file__).parent / "trial"


def score():
    packets, manifest = build()
    assert manifest == json.loads((TRIAL / "manifest.json").read_text(encoding="utf-8-sig"))
    marks = json.loads((TRIAL / "marks.json").read_text(encoding="utf8"))
    assert set(marks) == set(manifest)
    results = {m: {"checks": [], "design": 0, "citing": 0, "characters": 0, "over_limit": []}
               for m in MODES}
    answers = [(TRIAL / f"reader{j}.txt").read_text(encoding="utf8").strip().splitlines()
               for j in range(1, 4)]
    for i in range(6):
        for j, lines in enumerate(answers):
            key = f"{j+1}.{i+1}"
            line = lines[i]
            assert len(lines) == 6 and line.startswith(str(i+1))
            checks, design, reason = marks[key]
            assert re.fullmatch("[01]{2}", checks) and design in (0, 1) and reason
            row = manifest[key]
            r = results[row["mode"]]
            r["checks"].append(checks.count("1"))
            r["design"] += design
            r["characters"] += row["chars"]
            cites = set(re.findall(r"\b[1-6][ab]\b", line))
            assert cites <= packets[j][i]["notes"].keys(), (key, cites)
            r["citing"] += bool(cites)
            if len(line.split()) - 1 > 60:
                r["over_limit"].append(key)
    for mode, r in results.items():
        r["total"] = sum(r["checks"])
        diffs = [a-b for a, b in zip(results["associated"]["checks"], r["checks"])]
        r["oppenheimer_wins_ties_losses"] = [sum(d > 0 for d in diffs), diffs.count(0), sum(d < 0 for d in diffs)]
    return results


if __name__ == "__main__":
    print(json.dumps(score(), indent=2))

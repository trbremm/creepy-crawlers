"""Reconcile the #821 catalog with the current shelf without touching installed state."""
from collections import defaultdict
import json
import subprocess
from . import ROOT, harvest, growth, load

BASE = "4ab0f71b05e82c61f5544d059f97d1c46c046135"


def reconcile():
    snapshot = harvest.inputs(ROOT, BASE)
    result = harvest.extract(snapshot)
    prior = json.loads(subprocess.check_output(
        ["git","show",BASE+":insight/grown.json"], cwd=ROOT))
    current = result["verified"]
    for key in ("studies","proofs","recipes"):
        if any(current[key].get(k) != v for k,v in prior[key].items()):
            raise ValueError(f"prior {key} changed")
    old = set(prior["studies"])
    manual = set(load(growth.BASE)["studies"])
    expected = old | {"seam-select", "seam-meaning-query"}
    groups = defaultdict(list)
    for key,row in sorted(result["studies"].items()):
        status = row["status"]
        required = "verified" if key in expected else "manual" if key in manual else "unmapped"
        if status != required:
            raise ValueError((key, status, required))
        if status == "unmapped":
            reason = "No complete source and port match for " + ", ".join(sorted(row["parts"]))
            groups[reason].append(key)
    if len(result["studies"]) != 214 or len(old) != 5 or len(manual) != 5:
        raise ValueError("unexpected baseline")
    return dict(base=BASE, verified=sorted(expected), manual=sorted(manual),
                summary=result["summary"], unresolved=groups)


if __name__ == "__main__":
    print(json.dumps(reconcile(), indent=2, sort_keys=True))

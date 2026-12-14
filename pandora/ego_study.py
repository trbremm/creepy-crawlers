"""Reprice fixed replay audits. Do not mix the controls into calibration."""
from copy import deepcopy

from .catalog import catalog
from .ego import plan, signals
from .levels import levels


def study():
    entries = catalog()
    rows = []
    for i in range(8):
        data = levels(entries, "check", format(i, "03b"))
        case, actions = data["case"], data["volume_actions"]
        seen = signals(case, actions)
        fault = any(case[k] != case["reference"] for k in ("placed", "shared"))
        rows.append((seen, fault))
        print(case["bits"], seen, "reader fault", fault)
        if not fault and not seen["volume"]:
            clean = deepcopy(case), dict(actions)
    for policy in ("none", "action", "read", "reader", "all"):
        checks = missed = 0
        for seen, fault in rows:
            reader = policy in ("reader", "all") or seen.get(policy, False)
            volume = policy == "all" or (policy != "none" and seen["volume"])
            checks += int(reader) + int(volume)
            missed += int(fault and not reader) + int(seen["volume"] and not volume)
        print(policy, checks, "checks", missed, "missed", [checks + p*missed for p in (1, 2, 8)])
    for price in (1, 2, 8):
        plans = [plan(entries, "check", format(i, "03b"), price) for i in range(8)]
        checks = sum(p["checks"] for p in plans)
        missed = sum(fault and "mismatches" not in p for (_, fault), p in zip(rows, plans))
        print("Ego", price, checks, "checks", missed, "missed", checks + price*missed)
    case, actions = clean
    edited = dict(actions, placed="close" if actions["placed"] == "challenge" else "challenge")
    print("volume edit", case["bits"], signals(case, edited))
    for key in ("placed", "shared"):
        case[key]["read"] = [1-v for v in case[key]["read"]]
    print("common error", case["bits"], signals(case, actions))


if __name__ == "__main__":
    study()

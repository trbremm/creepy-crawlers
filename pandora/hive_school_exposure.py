"""Check whether curriculum conditions reached the body, even when present in the world."""
import json
from pathlib import Path
import sys
from .hive_school import call, roster, worker_command, sha256, put, room


def missing(row):
    return bool(row["mask"] & 2) and row["slip"] == 0


def check(folder, case):
    seed = case["seed"]
    home = folder/f"{seed}-hive"
    data = (home/"1.json").read_text(encoding="utf8")
    if sha256(data.encode()).hexdigest() != json.loads((home/"lessons.json").read_bytes())[0]["checkpoint"]:
        raise ValueError("Nursery changed")
    prior = json.loads(data)
    original = case["rows"][7]
    if room(seed, 7, prior)["row"] != original:
        raise ValueError("Changed original world")
    if not missing(original):
        return dict(seed=seed, status="observed")
    # Translate grip only. The centre now samples sin(pi/2)*cos(0).
    from math import pi

    x = pi/2/(54-12*12/51)
    y = -12*x/51
    grip_offset = [x-.15,y-.115]
    boards = roster(include_aurora=True)
    child = call(worker_command(boards, "school"), dict(boards=boards, seed=seed, mask=7,
                 offset=[0,0], gripOffset=grip_offset, prior=prior))["row"]
    return dict(seed=seed, status="open" if missing(child) else "elicited",
                originalSlip=original["slip"], gripOffset=grip_offset, child=child)


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    forks = json.loads((folder/"forks.json").read_bytes())
    rows = [check(folder, r) for r in forks]
    put(folder/"exposure.json", json.dumps(rows, indent=2))
    print([(r["seed"], r["status"], r.get("child",{}).get("slip")) for r in rows])

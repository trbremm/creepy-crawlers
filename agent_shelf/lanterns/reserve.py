"""Replay a worker's allowances into a frozen drive counter and choose the next port."""
import json
import sys
from pathlib import Path
import numpy as np
from direct import HERE, submit, JOBS

sys.path.insert(0, str(HERE.parents[1] / "decide"))
from integrator import Counter


def selection(level):
    return "expression" if level <= .55 else "function"


def measure(normalize=True):
    rows = []
    for seed in (1, 2, 3):
        part = f"twoway_s{seed}"
        c = Counter(2, m=1, ns=16, seed=0, part=part, start=1.0)
        # A worker starts after exactly 16 fill ticks. The stock probe uses 18.
        full = c.level().copy()
        used = np.zeros(2, dtype=int)
        for turn in range(3):
            for i, size in enumerate((180, 350)):
                raw = float(c.level()[i])
                level = raw / float(full[i]) if normalize else raw
                exact = int(16-used[i])
                rows.append(dict(part=part, turn=turn, cap=size, remaining=exact,
                                 level=level, raw=raw, route=selection(level),
                                 reference=selection(exact/16), held=selection(1)))
            if turn < 2:
                for tick in range(7):
                    mask = np.array([tick < 4, True])
                    c.tick(np.zeros(2, dtype=bool), mask)
                    used += mask
    return rows


def dispatch(row, folder, name, full, gap):
    # The neural signal selects the request. The ledger can refuse but never reroute.
    narrow = row["route"] == "expression"
    cap = 80 if narrow else row["cap"]
    if (cap + 49)//50 > row["remaining"]:
        raise ValueError("Insufficient allowance")
    instruction = ("Return only the missing Python expression, no prose." if narrow
                   else "Return one complete Python function, no prose.")
    submit(folder, name, instruction, gap if narrow else full, cap)


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    folder.mkdir(parents=True)
    rows = measure(normalize="--stock" not in sys.argv)
    (folder / "meter.json").write_text(json.dumps(rows, indent=2))
    for row in rows:
        print(row["part"], row["cap"], row["remaining"], round(row["level"], 3),
              row["route"], "expected", row["reference"], flush=True)
    if "--patch" in sys.argv:
        # Each job owns a separate allowance. The histories up to this point
        # are identical within a cap, so reuse the frozen signal for each.
        for name, row, full in [("mirror", rows[4], JOBS["link"]),
                                ("duet", rows[4], JOBS["twins"]),
                                ("edge", rows[5], "Repair the mechanic"),
                                ("numbers", rows[5], "Repair the renderer"),
                                ("indices", rows[5], "Repair the guide")]:
            saved = HERE / "drafts" / "meter1" / (name + ".prompt")
            dispatch(row, folder, name, full, saved.read_text(encoding="utf-8").split("\n\n", 1)[1])

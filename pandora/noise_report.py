"""Audit allocation counts independently of the training environment."""
import json
from pathlib import Path
from statistics import mean


def summarize(folder=Path(__file__).resolve().parents[1]/"escher/noise"):
    groups = {}
    for seed in (11, 29, 47):
        trial = json.loads((folder/f"{seed}.json").read_bytes())
        mask = set(trial["mask"])
        if trial["seed"] != seed or len(mask) != 360 or not mask <= set(range(1600)):
            raise ValueError("invalid placement")
        records = json.loads((folder/f"views/{seed}.json").read_bytes())
        for world, arms in trial["results"].items():
            for arm, row in arms.items():
                records[world+"-"+arm] = row
        records["recovery"] = records["linked-predict"]["return"]
        for name, row in records.items():
            kept = set(row["divided"])
            if (len(kept) != 600 or not kept <= set(range(1600))
                    or len(kept & mask) != row["nuisance"] or len(row["errors"]) != 12):
                raise ValueError(f"unmatched allocation or exam for {seed} {name}")
            groups.setdefault(name, []).append(row)
    for name, rows in groups.items():
        if len(rows) != 3:
            raise ValueError(f"missing trial for {name}")
        yield (name, [r["nuisance"] for r in rows], round(mean(r["mean"] for r in rows), 3),
               round(mean(r["outside"] for r in rows), 3), sum(r["teacher"] for r in rows),
               sum(r["own"] for r in rows))


def report():
    print("Condition | checker splits (11,29,47) | error | outside | independent/36 | own/36")
    for row in summarize():
        print(*row, sep=" | ")

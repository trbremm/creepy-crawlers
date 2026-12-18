"""Replay a saved Dreamscape round in a fresh worker, with no writes to the run."""
import json
from pathlib import Path
import sys

from .dreamscape import play, roster


def check(folder, number):
    def read(name):
        return json.loads((folder/name).read_text(encoding="utf-8"))

    record = read(f"round-{number:05}.json")
    prior = {} if number == 1 else read(f"save-{number-1:05}.json")["states"]
    boards = roster("aster_turtles" in record["stats"], "lumen" in record["stats"], "lumen_peer" in record["stats"],
                    together="lumen_third" in record["stats"], include_aurora="aurora" in record["stats"])
    # Replay old audited rooms with the waking parent. Continuing a life
    # instead uses the new roster and begins counting rests at the boundary.
    if "yang" in boards and "cycle" not in record["stats"]["yang"].get("audit", {}):
        from mendel import partners
        boards["yang"] = partners.yang()
    legacy = "audit" not in next(iter(record["stats"].values()))
    terrain = "terrain" in next(iter(record["stats"].values())).get("audit", {})
    result = play(boards, prior, number-1, record["seed"]-number+1, legacy=legacy, terrain=terrain)
    for row in result["stats"].values():
        if "arrival" in row:
            row["arrived"] = int(row["arrival"] is not None)
    if result["stats"] != record["stats"]:
        raise ValueError("Changed measurements")
    if (folder/f"save-{number:05}.json").exists():
        if result["states"] != read(f"save-{number:05}.json")["states"]:
            raise ValueError("Changed checkpoint")
    print("Matched round", number)


if __name__ == "__main__":
    check(Path(sys.argv[1]), int(sys.argv[2]))

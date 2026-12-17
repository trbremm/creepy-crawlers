"""Read-only placement test for Yin on the still floor."""
import json
from pathlib import Path
import sys

from mendel.partners import yin
from .dreamscape import play


def study(folder):
    rounds = [json.loads(p.read_bytes())["stats"] for p in sorted(folder.glob("round-*.json"))]
    rooms = {}
    for name in ("yin", "yang"):
        rooms[name] = {}
        for room in sorted({d[name]["room"] for d in rounds}):
            rows = [d[name] for d in rounds if d[name]["room"] == room]
            rooms[name][room] = dict(rounds=len(rows), stalled=sum(r["stalled"] for r in rows),
                                     whole=sum(r["stalled"] == 180 for r in rows))
    tests = []
    boards = {"yin": yin()}
    for n in range(60, 481, 60):
        saved = json.loads((folder/f"save-{n:05}.json").read_bytes())
        prior = saved["states"]["yin"]
        trial = dict(after=n, start=prior["sample"]["position"], applied=prior["applied"])
        for arm in ("original", "centre"):
            if arm == "centre":
                prior["sample"]["position"] = [.15, .115]
            r = play(boards, {"yin": prior}, n, saved["seed"], legacy="profile" not in saved)
            trial[arm] = dict(r["stats"]["yin"], end=r["states"]["yin"]["sample"]["position"])
            if arm == "original" and n < len(rounds):
                assert r["stats"]["yin"] == rounds[n]["yin"]
        tests.append(trial)
    return dict(rooms=rooms, tests=tests)


if __name__ == "__main__":
    print(json.dumps(study(Path(sys.argv[1])), indent=2))

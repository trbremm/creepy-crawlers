"""Try a different gap, addressing cue or history on the saved schedule."""
import argparse
from .episode_check import archive, refer, Hive, BASE, MOTH


def play(mode, delay, cue, swap):
    hive = Hive(program=archive())
    first, other = (1, 0) if swap else (0, 1)

    def show(label, *event, hunger="000"):
        r = hive.tick(*event, hunger=hunger)
        states = []
        for i in range(3):
            p = f"b{i}_"
            if r[p+"valid"]:
                state = "following" if r[p+"active"] else "quiet" if r[p+"open"] else "stopped"
                states.append(f'{i} {("beetle","light","moth")[r[p+"target"]]} {state}')
        print(f'{label:24} light matches {r["matches"]}  ' + " | ".join(states))
        return r

    show("follow light", "new", first, BASE)
    show("hungry", hunger="100")
    for _ in range(delay):
        hive.tick(hunger="100")
    show("stop while hungry", "stop", first, hunger="100")
    if mode == "forget":
        show("forget first", "forget", first)
    r = show("follow moth", "new", other, MOTH)
    if mode == "fresh":
        show("new light pursuit", "new", 2, BASE)
    elif r["answer"] < 0:
        print("Cannot resume by name. No unique experienced pursuit.")
        return
    else:
        show("resume by name", "resume", r["answer"])
    lanes = (first, 2 if mode=="fresh" else other)
    lane = refer(hive.out, cue, lanes, first)
    if lane is None:
        print("No unique address. Left the pursuits unchanged.")
    else:
        show("stop " + cue, "stop", lane)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("resume", "fresh", "forget"))
    parser.add_argument("--delay", type=int, default=17)
    parser.add_argument("--cue", default="the earlier one")
    parser.add_argument("--swap", action="store_true")
    args = parser.parse_args()
    play(args.mode, args.delay, args.cue, args.swap)

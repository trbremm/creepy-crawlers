"""Freeze the listener and place a selectable mirror at the memory input."""
from .study import TABLES, grow
from .returning import play, compile_policy, policy, returns, WORLDS, FEE, save
from .visits import oracle

MIRROR = grow(["mirror","x"])
P = policy()
BOARDS = compile_policy(P)
ACTIONS = ("forget","carry","mirror","twice","trust","trust_mirror")


def losses(events):
    out = dict.fromkeys(ACTIONS,0)
    for old,t,x in events:
        h = old[1]
        for name,bit in zip(ACTIONS,(None,h,MIRROR[h],MIRROR[MIRROR[h]],h,MIRROR[h])):
            miss,buy = play(P,BOARDS,t,x,bit,"none" if name.startswith("trust") else "select")
            out[name] += FEE*buy + 32*miss
    return out


def main():
    report = []
    for changes in range(17):
        practice = [(old,t,x) for old in TABLES for t in returns(old,changes,16)
                    for x in WORLDS]
        costs = losses(practice)
        assert costs["carry"]==costs["twice"]
        # Freeze the cheapest routing decision before reversing the order and
        # exchanging both physical labels. No change probability enters play.
        choose = min(ACTIONS,key=costs.get)
        three = min(ACTIONS[:3],key=costs.get)
        test = [(tuple(1-b for b in old),tuple(1-b for b in t),x)
                for old,t,x in reversed(practice)]
        measured = losses(test)
        assert measured==costs
        best = oracle(changes,16)
        report.append([changes,three,choose,measured[three],measured[choose],best])
    for row in report:
        print(*row)
    save("seam",report)
    assert all(r[-1]==r[-2] for r in report)


if __name__=="__main__":
    main()

"""#840. Same synthetic histories and random draws across frozen readers."""
import json
import random
from .seebug_difficulty import ROOT, collect, prepare, frozen, targets


def pairs():
    rng = random.Random(84019)
    for i in range(24):
        start, side = i % 4, (i // 4) % 2
        sides = [side] + [rng.randrange(2) for _ in range(10)] + [side]
        streams = []
        for flip in (11, 0):
            value = start
            stream = [2 * start]
            for j, address in enumerate(sides):
                if j == flip:
                    value ^= 1 << (1 - address)
                stream.append(2 * value + address)
            streams.append(stream)
        expected = [start >> 1, start & 1, side]
        assert streams[0][-1] == streams[1][-1]
        assert all(targets(s, "M", True)[0] == expected for s in streams)
        yield streams, expected


def run():
    law = json.loads((ROOT/"school.json").read_bytes())
    state = prepare(collect(29), law, "intact", "use")
    k, m = state["reader"]["keys"]
    data = list(pairs())
    report = {}
    for arm, row in [("intact",m), ("mix40",[.6*b+.4*a for a,b in zip(k,m,strict=True)]),
                     ("scale50",[.5*b for b in m]), ("mix75",[.25*b+.75*a for a,b in zip(k,m,strict=True)])]:
        fork = dict(state,reader=dict(state["reader"], keys=[k,row]))
        result = {}
        for j, label in enumerate(("near","deep")):
            answers = frozen(fork, [(s[j],"M") for s,_ in data])
            hits = [int(a["reply"] == y) for a,(_,y) in zip(answers,data,strict=True)]
            result[label] = dict(correct=sum(hits), hits=hits,
                                 lost=sorted(set(a["lost"] for a in answers)))
        report[arm] = result
    print(json.dumps(report,indent=2))


if __name__ == "__main__":
    run()

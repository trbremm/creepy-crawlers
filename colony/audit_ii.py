"""Independent finite judge. Run python colony/audit_ii.py with Node available."""
import json
import subprocess
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROWS = list(product(range(2), repeat=3))
DEVICES = list(product(range(2), repeat=2))


def bits(row):
    return "".join(map(str, row))


def read(tree, row):
    if isinstance(tree, str):
        return row["xyzwvq".index(tree)]
    table, *args = tree
    return int(table[int(bits(read(a, row) for a in args), 2)])


def vector(tree):
    return bits(read(tree, r) for r in ROWS)


# Observe actual paid practice inputs. Exercise the live selector independently
# of the trial loop with every memory state and both receivers.
probe = r"""
const C=require("../docs/colony/colony.js"), I=require("../docs/colony/inquiry.js");
const start=C.session, practice=[];
C.session=(ps,...args)=>{
  const s=start(ps,...args);
  practice.push([ps[0].gene,s.events]);
  return s;
};
const {develop}=require("./inquiry.cjs"), development=develop();
const scores=[];
for(const sink of ["0111","0001"]) for(const seen of [[],[0],[1],[0,1]])
  scores.push(I.choose(development.tree,C.rows(3),seen,sink,["0110","x","y"]).scores);
console.log(JSON.stringify({practice,development,scores}));
"""


def audit():
    data, genome = (json.loads((HERE / name).read_text())
                    for name in ("second.json", "scientist.json"))
    live = json.loads(subprocess.check_output(["node", "-e", probe], cwd=HERE))
    dev = data["development"]
    assert live["development"] == dev and dev["tree"] == genome["tree"]
    ledger = [0] * 8
    for (device, archived, z, allowed), episode, (gene, events) in zip(
            product(DEVICES[:2], range(2), range(2), range(2)),
            dev["episodes"], live["practice"], strict=True):
        assert gene == [bits(device), "x"]
        assert [e["input"] for e in events if e["kind"] == "ask"] == [[0]] * allowed
        pool = [g for g in DEVICES if not archived or g[0] == device[0]]
        eliminated = sum((g[0] | z) != (device[0] | z) for g in pool) if allowed else 0
        pins = [1-archived, 1-z, allowed]
        assert (episode["pins"], episode["net"], episode["calls"]) == (pins, eliminated-1, allowed)
        ledger[int(bits(pins), 2)] += eliminated-1
    assert ledger == dev["ledger"] and vector(dev["tree"]) == bits(int(n > 0) for n in ledger)
    print("Practice: 000,001 only, 8 paid calls all on wire 0, devices 00/01")

    scores = iter(live["scores"])
    for fresh in (False, True):
        def outcomes(g):
            return bits((g[x ^ y] & z if fresh else g[x ^ y] | z) for x, y, z in ROWS)

        target = bits(int((x != y and z) if fresh else (x == y or z)) for x, y, z in ROWS)
        for seen in ([], [0], [1], [0, 1]):
            rivals = [outcomes(g) for g in DEVICES if all(g[i] == 0 for i in seen)]
            expected = [int(len(set(column)) > 1) for column in zip(*rivals)]
            assert next(scores) == expected
        if not fresh:
            assert vector(genome["board"]) == target
            assert len(data["subsets"]) == 256
            for mask, reported in enumerate(data["subsets"]):
                matches = [outcomes(g) for g in DEVICES if all(
                    outcomes(g)[i] == target[i] for i in range(8) if mask >> i & 1)]
                assert reported == (target if len(matches) == 1 else "-"), mask
            unique = data["subsets"].count(target)
            print("Menus:", unique, "unique solutions,", 256-unique, "ambiguous across four unary rivals")
            runs = data["noSeed"]
        else:
            assert data["fresh"]["retained"]["inherited"] == {"tree": genome["tree"]}
            runs = [data["fresh"]["populations"][name][phase]
                    for name in ("inherited", "self", "method", "control")
                    for phase in ("first", "repair", "retest")]
        for run in runs:
            assert vector(run["board"]) == run["vector"] == target
            assert run["calls"] == len(run["trace"]) + 1
            pool = {}
            for event in run["trace"]:
                i = int(event["row"], 2)
                current = pool.setdefault(event["id"], list(map(outcomes, DEVICES)))
                assert len({g[i] for g in current}) > 1
                if event["status"] == "reply":
                    x, b, z = ROWS[i]
                    assert event["wire"] == x ^ b
                    raw = event["reply"]
                    y = raw & z if fresh else raw | z
                    assert y == event["y"]
                    assert event["pass"] == (target[i] == str(y))
                    pool[event["id"]] = [g for g in current if g[i] == str(y)]
            assert pool[run["id"]] == [target]
        print(target, len(runs), "traces agree with independent rival splits and export")


if __name__ == "__main__":
    audit()

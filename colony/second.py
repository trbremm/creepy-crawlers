"""Run from root with python -m colony.second. No external service."""
import json
import subprocess
from pathlib import Path


from .study import port, report
from .guest import evaluate, use

HOME = Path(__file__).parent


def node(name, material=None):
    raw = subprocess.check_output(["node", str(HOME / name)], input=json.dumps(material),
                                  text=True, timeout=30)
    return json.loads(raw)


def audit(data):
    assert data["odd"] == json.loads((HOME / "odd-ii.json").read_text())
    assert evaluate(json.loads((HOME / "first-ii.json").read_text())["vector"]) == 6
    for method, menus in data["comparison"].items():
        for i, counts in enumerate(menus):
            assert sum(counts.values()) == (960 if method == "random" else 120)
            successes = 0
            for key, n in counts.items():
                vector, calls = key.split("/")
                assert int(calls) <= 32
                if vector != "-":
                    assert evaluate(vector) == 8
                    successes += n
            assert successes == (240 if method == "random" else
                                 0 if method in ("enumerate", "repeat") or
                                 (method == "novel" and i) else 120)
    assert len(data["subsets"]) == 256
    for mask, vector in enumerate(data["subsets"]):
        possible = bool(mask & 0x41 and mask & 0x14)
        assert (vector != "-") == possible
        if possible:
            assert evaluate(vector) == 8
    assert data["flips"][3] == [[1,1,True],[0,1,True]]
    assert data["flips"][2] == [[1,1,False],[0,0,True]]
    for name in ("normal", "help", "exhaustive", "unfamiliar"):
        assert evaluate(data[name]["vector"]) == 8
    assert data["short"]["status"] == "budget"
    for name in ("impossible", "masked"):
        assert data[name]["id"] is None
    assert all(evaluate(t["vector"]) == 8 for t in data["noSeed"])


def graduate(data, genome):
    # Deterministic local tutors. Copy just the declared material across a
    # process boundary. Answer assistance is consumed then deleted.
    probes = [list(map(int, t["row"])) for t in data["normal"]["trace"] if t["id"] == "K"]
    teacher = port(genome["board"])
    lesson = {"answer": [teacher(*r) for r in probes], "demo": probes,
              "method": ["0001", ["0001", "x", "y"], "z"]}
    baseline = {"policy": "novel"}
    gifts = {"zero": baseline, "answer": baseline, "demo": {"policy": "demo", "demo": probes},
             "method": {"tree": lesson["method"]}, "dependent": baseline,
             "inherited": {"tree": genome["tree"]}, "control": {"policy": "rivals"},
             "simple": {"tree": ["0001","x","y"]}, "self": {"tree": data["development"]["tree"]}}
    # Run assisted practice. The dependent receives gating on loan.
    practice = node("practice.cjs", dict(lesson=lesson, gifts=gifts))
    assert all(evaluate(t["vector"]) == 8 for t in practice.values())
    result = node("graduation.cjs", gifts)
    result.update(lesson=lesson, practice=practice, retained=gifts)
    for name, record in result["populations"].items():
        if name in ("zero", "answer", "demo", "dependent"):
            assert record["first"]["id"] is None
        else:
            for phase in ("first", "repair", "retest"):
                board = record[phase]["board"]
                assert report(board, lambda x, y, z: (x ^ y) & z)["correct"] == 8
            assert [r["pass"] for r in record["review"]] == [True, False]
    for i, fault in enumerate(result["diagnosis"]):
        assert fault["inside"]["survivors"] == [i]
        assert report(fault["board"])["correct"] == evaluate(fault["after"]) == 8
    for trial in result["recursive"]:
        assert report(trial["board"], lambda *args: all(args), "xyzw")["correct"] == 16
    return result


def main():
    data = node("inquiry.cjs")
    audit(data)
    genome = json.loads((HOME / "scientist.json").read_text())
    data["compiled"] = {
        "selector": report(genome["tree"], lambda *r: all(r)),
        "organ": report(genome["organ"], lambda x,y,z,w,v,q:
                        q and not z and not (v if x ^ y else w), "xyzwvq"),
        "board": report(genome["board"])}
    assert all(r["correct"] == r["total"] for r in data["compiled"].values())
    data["guest"] = use(port(genome["tree"]))
    assert data["guest"]["assisted"]["correct"] == 2 and data["guest"]["disabled"]["correct"] == 1
    data["fresh"] = graduate(data, genome)
    stale = data["fresh"]["stale"]
    assert all(t["pass"] for t in stale["history"]) and stale["next"]["index"] == -1
    assert evaluate(stale["live"]) == 6
    data["economy"] = node("price.cjs")
    data["social"] = node("social.cjs")
    assert report(data["social"]["joined"], lambda *args: all(args))["correct"] == 8
    (HOME / "second.json").write_text(json.dumps(data, indent=2) + "\n")
    print(data["compiled"], data["guest"], data["fresh"]["stale"])


if __name__ == "__main__":
    main()

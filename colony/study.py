"""Reproduce the finite Colony card. Run python -m colony.study from the repository root."""
import json
import subprocess
from copy import deepcopy
from itertools import product
from pathlib import Path
from basis import language
from .consumer import check

HERE = Path(__file__).parent
PINS = "xyzwv"
DIRECT = ["0111", ["0110", "x", "y"], "z"]


def compile_tree(tree, pins="xyz"):
    """Read literal truth words into the existing shelf grammar, no synthesis."""
    shelf = {}

    def lower(t, depth=0):
        if depth > 8:
            raise ValueError("depth")
        if isinstance(t, str) and t in list(pins):
            return t
        if not isinstance(t, list) or not 2 <= len(t) <= 4:
            raise ValueError("tree")
        table, *args = t
        if not isinstance(table, str) or len(table) != 2**len(args) or set(table) - set("01"):
            raise ValueError("gate")
        name = "g_" + table
        shelf[name] = table
        return [name, *(lower(a, depth+1) for a in args)]

    cell = lower(tree)
    return language.compile_bit(cell, pins, shelf)


def port(tree, pins="xyz"):
    program = compile_tree(tree, pins)
    return lambda *bits: next(language.run(program, [bits]))


def central(x, y, z):
    return int(x == y or z)


def outer(x, y, z, w, v):
    return int(central(int(x != w), y, z) or v)


def report(tree, judge=central, pins="xyz"):
    program = compile_tree(tree, pins)
    samples = list(product((0, 1), repeat=len(pins)))
    outputs = list(language.run(program, samples))
    misses = [''.join(map(str, r)) for r, b in zip(samples, outputs) if judge(*r) != b]
    return dict(correct=len(samples)-len(misses), total=len(samples), misses=misses,
                vector=''.join(map(str, outputs)), steps=len(program["steps"]))


def node(tree=None):
    command = ["node", str(HERE / "trials.cjs")]
    if tree:
        command.append("nested")
    return json.loads(subprocess.check_output(command, input=json.dumps(tree), text=True, timeout=15))


def main():
    data = node()
    cases = data["trials"]
    parent = cases["full"]["genome"]
    # Save the material before testing new instances. This file alone enters the next process.
    path = HERE / "community.json"
    path.write_text(json.dumps(parent) + "\n")
    child = json.loads(path.read_text())
    check(central)
    check(port(child))
    cut = deepcopy(child)
    cut[1] = cut[1][1]
    assert cut == DIRECT
    try:
        check(port(cut))
    except AssertionError as e:
        data["consumer_rejected"] = e.args[0]
    else:
        raise AssertionError("consumer accepted a cut")
    # Change only bindings, keep all gate words and arities.
    shuffled = deepcopy(child)
    shuffled[1][1][2], shuffled[2] = shuffled[2], shuffled[1][1][2]
    two = deepcopy(child)
    two[1] = ["10", two[1]]
    replaced = deepcopy(child)
    replaced[1][0] = "11"
    flat = ["11010111", "x", "y", "z"]
    trees = dict(direct=DIRECT, acquired=parent, child=child, flat=flat, shuffled=shuffled,
                 replaced=replaced, cut=cut, restored=child, double=two,
                 **{k: cases[k]["genome"] for k in ("manual","advert","masked","exchange","repair","stale")})
    data["boards"] = {k: report(t) for k, t in trees.items()}
    assert data["boards"]["direct"]["vector"] == data["direct"]
    assert all(data["boards"][k]["correct"] == 8 for k in
               ("acquired","child","flat","restored","manual","exchange","repair"))
    assert all(data["boards"][k]["correct"] < 8 for k in
               ("direct","double","masked","advert","stale","replaced","cut","shuffled"))
    # Each primitive on any allowed subset of pins, including repetitions.
    data["individuals"] = {}
    for gene in ("0110","0111","10","11","01"):
        data["individuals"][gene] = max(report([gene,*args])["correct"]
                                        for args in product("xyz", repeat=len(gene).bit_length()-1))
    assert max(data["individuals"].values()) < 8
    # An equal step ceiling for two compiled alternatives. No provider directory.
    data["step_caps"] = {str(cap):[k for k in ("child","flat")
                           if data["boards"][k]["steps"] <= cap] for cap in (9,12)}
    # Fresh contexts with no external service, training examples or stored answers.
    hold = list(product([1], (0,1), (0,1)))
    data["graduation"] = {}
    for name, origin, retain in (("zero","full",True),("assisted","helper",True),
                                 ("dependent","helper",False),("inherited",None,True),
                                 ("control","simple",True)):
        prior = cases[origin] if origin else cases["helper"]
        frozen = json.loads(json.dumps(prior["genome"])) if retain else DIRECT
        def score(t):
            ask = port(t)
            return sum(ask(*r) == central(*r) for r in hold)
        data["graduation"][name] = dict(before=score(DIRECT if origin else frozen),
            observed=prior["value"] if origin else None, calls=prior["cost"] if origin else 0,
            after=score(frozen), total=len(hold), ancestry=origin or "helper.genome")
    assert [r["after"] for r in data["graduation"].values()] == [4,4,2,4,4]
    data["second"] = node(child)
    nested = data["second"]["nested"]["genome"]
    data["higher"] = report(nested, outer, PINS)
    assert data["higher"]["correct"] == 32
    # Independent compositions with equal truth and different physical carriers.
    for tree in (cases["helper"]["genome"], cases["exchange"]["genome"]):
        assert node(tree)["nested"]["genome"] == nested
    broken = deepcopy(nested)
    broken[1][1][0] = "01"
    data["higher_cut"] = report(broken, outer, PINS)
    assert data["higher_cut"]["misses"]
    fresh = data["second"]["postWithdrawal"]["genome"]
    data["fresh"] = report(fresh, lambda x,y,z: int(x != y and z))
    paired = data["second"]["groups"]["genome"]
    def joint(x, y, z, w, v, q):
        return int(central(int(x != w and v), y, z) or q)
    data["paired"] = report(paired, joint, "xyzwvq")
    assert data["fresh"]["correct"] == 8 and data["paired"]["correct"] == 64
    # Remove each community's inverter in turn without changing execution cost.
    data["paired_interventions"] = []
    for path_to_gate in [(1,1), (1,1,1,1,1)]:
        variant = deepcopy(paired)
        gate = variant
        for index in path_to_gate:
            gate = gate[index]
        assert gate[0] == "10"
        gate[0] = "01"
        effect = report(variant, joint, "xyzwvq")
        assert effect["misses"] and effect["steps"] == data["paired"]["steps"]
        data["paired_interventions"].append(dict(path=path_to_gate, **effect))
    # Compare hereditary changes under the old link and a changed organ.
    new_a = ["0111", ["1001", "x", "y"], "z"]
    data["adapt"] = {k: report(t)["correct"] for k, t in
                     [("neither", DIRECT), ("link", child), ("organ", new_a),
                      ("both", ["0111", ["10", new_a[1]], "z"])]}
    assert list(data["adapt"].values()) == [4,8,8,4]
    # Dual independent consumers of readout. Expose a cold, one-bit query per row.
    events = []
    for name in ("masked","full","warm","stale","repair","removed"):
        for i, e in enumerate(cases[name]["events"]):
            events.append(dict(address=[name,i], **e))
    data["scavenger"] = dict(order=["direct","masked","child","flat"],
        columns=[list(map(int, col)) for col in zip(*(data["boards"][k]["vector"]
                 for k in ("direct","masked","child","flat")))])
    for name,r in data["second"].items():
        events.extend(dict(address=["second",name,i], **e) for i,e in enumerate(r["events"]))
    data["observer"] = events
    data["dreamwalker"] = {}
    for provider in ("M","K"):
        replies = [e for e in cases["full"]["events"] if e["kind"]=="reply" and e["id"]==provider]
        word = "".join(str(e["input"][0]) for e in replies)
        data["dreamwalker"][provider] = [dict(word=word,t=i+1,x=e["input"][0],y=e["output"])
                                         for i,e in enumerate(replies)]
    data["ancestry"] = {"community.json":"trials.full.bind", "second.nested":"community.json",
                        "trials.helper":"deterministic nursery export, 10",
                        "second.postWithdrawal":"gap1 + gap2, local unary enumeration",
                        "second.groups":["second.postWithdrawal","community.json"]}
    (HERE/"evidence.json").write_text(json.dumps(data, indent=2)+"\n")
    print(data["boards"], data["higher"], data["higher_cut"])


if __name__ == "__main__":
    main()

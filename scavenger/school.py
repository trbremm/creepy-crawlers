"""Development only. Run before opening any transfer cases."""
from itertools import product
import json
from .grow import (BASE, LIB, BITS, HERE, ROOT, assemble, collect, compiled, extract,
                   learn, observe_gate, scores, trial, propose, compile_bit, table, grammar)


def source():
    def digit(a,b,q):
        return ((a+b) >> q) & 1
    return [
        ("g0", 3, lambda q,a,b: a if q else b),
        ("g1", 3, digit),
        ("g2", 3, lambda x,y,z: digit(x,z,digit(x,y,z))),
        ("g3", 3, lambda i,x,y: (x,y)[i]),
        ("g4", 3, lambda x,y,z: (x ^ y) & z),
        ("g5", 2, lambda x,y: x),
        ("g6", 2, lambda x,y: y),
        ("g7", 2, lambda x,y: x & y),
        ("g8", 2, lambda x,y: x | y),
        ("g9", 2, lambda x,y: x ^ y),
        ("g10", 2, lambda x,y: 1-(x & y)),
        ("g11", 2, lambda x,y: 1-x),
        ("g12", 2, lambda x,y: 1-y)]


def hive():
    routes = json.loads((ROOT/"agent_shelf/information/report.json").read_text())["pair"]["routes"]
    msg = routes["splitSB"]["message"]
    xyz = list(product((0,1), repeat=3))
    assert msg[0] == msg[2] == 0
    # Lower lane of the failed route. Ask which observed wire survives.
    r = extract("".join(str(v % 2) for v in msg), "abc")
    assert r["tree"] == "c"
    return dict(message=msg, port=r,
                old_hits=sum((m//2 ^ m%2) == (a ^ b) for m,(a,b,c) in zip(msg,xyz)),
                new_hits=sum((m//2 ^ m%2) == (a ^ c) for m,(a,b,c) in zip(msg,xyz)))


def develop():
    control = trial(BITS, lambda i:BITS[i][0], {})
    assert len(control[-1][-1]) == 2
    shelf = collect(source())
    shelf["first_miss"] = [r for r in shelf["attempts"] if "tree" not in r]
    for miss in shelf["first_miss"]:
        extras = {k:v for k,v in shelf["gates"].items() if len(v)==4 and v in ("0001","0110")}
        rec = extract(miss["observed"], miss["inputs"], 3, dict(BASE, **extras))
        shelf["attempts"].append(dict(port=miss["port"], basis=list(extras), **rec))
        if "tree" in rec:
            shelf["gates"][miss["port"]] = rec["observed"]
            shelf["ancestry"][miss["port"]] = [miss["port"]]
        shelf["deeper"] = extract(miss["observed"], miss["inputs"], 4)
    shelf["language"] = grammar(shelf["gates"])
    assert len(shelf["gates"]) == 12
    assert shelf["gates"]["g0"] == LIB["pick"] and shelf["gates"]["g1"] == LIB["digit"]
    assert table(compile_bit(["g3","a","c","b"],"abc",shelf["gates"]),3) == LIB["pick"]
    missing = extract(LIB["digit"], "abc", 1)
    assert "tree" not in missing
    alternate = extract("0110", "ab", 1, {"digit":LIB["digit"]})
    samples = {}
    for seed in (11,29,47):
        frozen, history = learn(shelf,seed)
        samples[seed] = history
        if seed == 11:
            first = frozen
        assert first == frozen
    pair = compiled(first["pair"])
    restored = trial(BITS, lambda i:BITS[i][0], {2:pair})
    assert len(restored[-1][-1]) == 1
    ask, steps = scores(first["genome"])
    # Record actual deployed decisions on development columns. Hide internals from copier.
    actions = []
    for rivals,i,_,_,_ in samples[11]["groups"]:
        x = tuple(t[i] for t in rivals)
        a,b,c,d = x
        actions.append(((pair[a,b],pair[c,d],pair[a,c]),ask[x]))
    copy = observe_gate(actions)
    assert scores(assemble(first["pair"],copy))[0] == ask
    maker = {"split":first["pair"]["observed"], "ask":copy["observed"]}
    connection = propose(maker["split"], maker["ask"], 0)
    joined = table(compile_bit(connection,"abyz",dict(p=maker["split"], q=maker["ask"])),4)
    return dict(shelf=shelf, frozen=first, maker=grammar(maker), copy=copy,
                control=control, restore=restored, native_steps=steps, failure=hive(),
                missing=missing, alternate=alternate, join=[connection,joined]), samples, actions


def save(name, value):
    path = HERE/name
    data = json.dumps(value, separators=(",",":"))+"\n"
    if path.exists():
        if path.read_text() != data:
            raise ValueError(f"{name} changed, choose a new version")
    else:
        path.write_text(data, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    result, samples, actions = develop()
    print(result["frozen"], result["failure"], result["native_steps"])
    save("v1.json",result)
    save("experience.json",samples)
    save("actions.json",actions)

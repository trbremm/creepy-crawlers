"""Lowering helpers: capability-plan lines -> wiring-file nodes (layer 3 -> 4 of the description ladder,
volumes/PLAN_ir.md; the IR thread owns the sheet and plan formats, this module only emits board nodes).

Today it emits the named scaffolds a plan line may ask for, as exact geometry ops, so a scaffold becomes
a declared board node instead of Python in the body:
    delay(nodes, src, k, name)             src k ticks late (zeros before)
    moving_mean(nodes, src, n, name)       mean of the last n values of a dip, current one included
    demodulator(...)                       water/twowant.py's carrier demodulator for one joint
Every helper writes into `nodes` (a module's node dict) and returns the name of its output node.
Ops used: times, over (hand rules), dip_x, plus, x_of, scale_dip, shift_dip, clip_dip (geometry).
"""
from fractions import Fraction


def _lit(x):
    return {"value": str(Fraction(x).limit_denominator(10**9))}


def ident(nodes, src, name, delay=0):
    """a dip passed through (scale 1), optionally read `delay` ticks late"""
    link = src if not delay else {"from": src, "delay": delay}
    nodes[name] = {"op": "scale_dip", "inputs": [link, _lit(1)]}
    return f"{name}.out"


def delay(nodes, src, k, name):
    """src k ticks late; a module input (@x) is first passed through a node, since delays read node outputs"""
    if src.startswith("@"):
        src = ident(nodes, src, f"{name}_in")
    return ident(nodes, src, name, delay=k)


def moving_mean(nodes, src, n, name):
    """(x(t) + x(t-1) + ... + x(t-n+1)) / n, history zero before the first tick (water/twowant.py Mean)"""
    if src.startswith("@"):
        src = ident(nodes, src, f"{name}_in")
    acc = None
    for d in range(n):
        a = f"{name}_a{d}"
        nodes[a] = {"op": "dip_x", "inputs": [src if not d else {"from": src, "delay": d}]}
        if acc is None:
            acc = f"{a}.out"
        else:
            nodes[f"{name}_s{d}"] = {"op": "plus", "inputs": [acc, f"{a}.out"]}
            acc = f"{name}_s{d}.out"
    nodes[f"{name}_x"] = {"op": "x_of", "inputs": [acc]}
    nodes[name] = {"op": "scale_dip", "inputs": [f"{name}_x.out", _lit(Fraction(1, n))]}
    return f"{name}.out"


def clamp(nodes, src, lo, hi, name):
    """src clamped to [lo, hi] (shift to centre, clip, shift back)"""
    mid, half = (Fraction(lo) + Fraction(hi))/2, (Fraction(hi) - Fraction(lo))/2
    nodes[f"{name}_c"] = {"op": "shift_dip", "inputs": [src, _lit(-mid)]}
    nodes[f"{name}_k"] = {"op": "clip_dip", "inputs": [f"{name}_c.out", _lit(half)]}
    nodes[name] = {"op": "shift_dip", "inputs": [f"{name}_k.out", _lit(mid)]}
    return f"{name}.out"


def demodulator(nodes, cord, ref, period, quarter, gain, name, floor=Fraction(1, 1000),
                lo=-1.5, hi=1.5):
    """One want riding a carrier: mean(cord * ref) / (gain * max(mean(ref * ref), floor)), clamped.
    ref is the carrier copy at this joint, already delayed for the quadrature want (quarter ticks)."""
    r = delay(nodes, ref, quarter, f"{name}_ref") if quarter else ref
    if r.startswith("@"):
        r = ident(nodes, r, f"{name}_ref")
    nodes[f"{name}_p"] = {"op": "times", "inputs": [cord, r]}
    nodes[f"{name}_q"] = {"op": "times", "inputs": [r, r]}
    mp = moving_mean(nodes, f"{name}_p.out", period, f"{name}_mp")
    mq = moving_mean(nodes, f"{name}_q.out", period, f"{name}_mq")
    nodes[f"{name}_o"] = {"op": "over", "inputs": [mp, mq, _lit(floor)]}
    nodes[f"{name}_g"] = {"op": "scale_dip", "inputs": [f"{name}_o.out", _lit(1/Fraction(gain))]}
    return clamp(nodes, f"{name}_g.out", lo, hi, name)


# ---- lowering a capability plan (layer 3) to a wiring file (layer 4) -------------------------------
# Node names carry their origin: "<want>__<label>__<rest>", label = a plan op (product, mean, divide,
# delay, add, gain, threshold), "part" for a shelf part, or "wire" for type glue and taps. rederive()
# reads the plan back from those names (the round trip, volumes/PLAN_ir.md). Unknown `does`, a missing
# parameter or a part the strip kernel cannot take is refused with a named gap, never guessed.

class Gap(Exception):
    pass


def _n(want, label, rest=""):
    return f"{want}__{label}__{rest}" if rest else f"{want}__{label}"


def _dip_plus(nodes, a, b, name):
    nodes[f"{name}_xa"] = {"op": "dip_x", "inputs": [a]}
    nodes[f"{name}_xb"] = {"op": "dip_x", "inputs": [b]}
    nodes[f"{name}_s"] = {"op": "plus", "inputs": [f"{name}_xa.out", f"{name}_xb.out"]}
    nodes[name] = {"op": "x_of", "inputs": [f"{name}_s.out"]}
    return f"{name}.out"


def _param(want, key):
    p = want.get("params", {})
    if key not in p:
        raise Gap(f"{want['_path']}: parameter {key} is not on the sheet")
    return Fraction(str(p[key]))


def _by(line, kind):
    return [b for b in line["by"] if b["kind"] == kind]


def _ops(line):
    return {b["op"] for b in _by(line, "op")}


def _walk(scope, path, out):
    for w in scope.get("wants", []):
        out[f"{path}/{w['id']}"] = dict(w, _path=f"{path}/{w['id']}", _scope=scope)
    for s in scope.get("scopes", []):
        _walk(s, f"{path}/{s['id']}", out)
    return out


def _chain_slices(part_id, n, parts):
    """an assembly of n slices of one part, exported already (volumes/assemblies)"""
    import json
    from .strip import ASSEMBLIES
    for f in sorted(ASSEMBLIES.glob("*.json")):
        spec = json.loads(f.read_bytes())
        if spec.get("kind") == "chain" and spec.get("pieces") == [[part_id, n]]:
            return f.stem
    raise Gap(f"no assembly of {n} x {part_id} (add volumes/assemblies/<name>.json and export it)")


def _ring_of(part_id, n):
    import json
    from .strip import ASSEMBLIES
    for f in sorted(ASSEMBLIES.glob("*.json")):
        spec = json.loads(f.read_bytes())
        if spec.get("kind") == "ring" and spec.get("part") == part_id and spec.get("n") == n:
            return f.stem
    raise Gap(f"no ring assembly of {n} x {part_id}")


STRIP_OK = None


def _strip_ok(pid):
    global STRIP_OK
    if STRIP_OK is None:
        from .strip import candidates
        STRIP_OK = {p: p_ is not None for p, _, p_, _ in candidates()}
    return STRIP_OK.get(pid, False)


def lower_twowant(sheet, plan):
    """The two-want fish plan -> (board, gaps). Templates exist for the `does` kinds this plan uses;
    any other kind is a gap. Head lines whose parts the strip kernel cannot take become gaps and their
    acts (s, v) become board inputs."""
    wants = _walk(sheet["scope"], "/" + sheet["scope"]["id"], {})
    lines = {ln["want"]: ln for ln in plan["lines"]}
    root = sheet["scope"]["id"]
    gaps, inputs = [], {}
    mods = {}
    for path, ln in lines.items():
        for b in _by(ln, "part"):
            from .strip import ASSEMBLIES
            if not _strip_ok(b["id"]) and not (ASSEMBLIES/f"{b['id']}.json").is_file():
                gaps.append(dict(want=path, missing="kernel", name=b["id"],
                                 why="the strip kernel cannot take this part's layout"))
        if ln["by"] and all(b["kind"] == "op" for b in ln["by"]) and "threshold" in _ops(ln):
            gaps.append(dict(want=path, missing="op", name="max", why="the vigour threshold reads eye.max()"))
    head = {p for p in lines if p.startswith(f"/{root}/head/")}
    for p in head:
        for port in wants[p]["acts"]:
            if port in sheet["scope"]["ports"]:
                inputs[port] = "dip64"
    n = sheet["scope"]["ports"]["y"]["size"]

    # /fish/body: clock (ring) and wave (chain)
    clock, wave = wants[f"/{root}/body/clock"], wants[f"/{root}/body/wave"]
    cl, wl = lines[clock["_path"]], lines[wave["_path"]]
    cpart = _by(cl, "part")[0]
    if "ring_slices" not in cpart.get("params", {}):
        raise Gap(f"{cl['want']}: the part entry has no ring_slices")
    ring = _ring_of(cpart["id"], int(cpart["params"]["ring_slices"]))
    chain = _chain_slices(_by(wl, "part")[0]["id"], n, None)
    parts = {"clock": dict(kernel="strip", id=ring, density=1), "wave": dict(kernel="strip", id=chain, density=1)}
    B = {}
    B[_n("clock", "wire", "field")] = {"op": "switch", "inputs": ["@closed", {"from": _n("clock", "wire", "t") + ".out", "delay": 1}, "@kick"]}
    B[_n("clock", "part")] = {"op": "clock", "inputs": [_n("clock", "wire", "field") + ".out"]}
    import json as _j
    from .strip import ASSEMBLIES
    rn = _j.loads((ASSEMBLIES/f"{ring}.json").read_bytes())["n"]
    B[_n("clock", "wire", "t")] = {"op": f"clock@{rn}", "inputs": [_n("clock", "part") + ".out"]}
    B[_n("clock", "wire", "c")] = {"op": "x_of", "inputs": [_n("clock", "part") + ".out"]}
    B[_n("wave", "wire", "in")] = {"op": "dip_x", "inputs": [{"from": _n("clock", "wire", "c") + ".out", "delay": 1}]}
    B[_n("wave", "part")] = {"op": "wave", "inputs": [_n("wave", "wire", "in") + ".out"]}
    bout = {"c": {"type": "dip64", "source": _n("clock", "wire", "c") + ".out"}}
    for k in range(n):
        src = _n("wave", "part") + ".out"
        if k:
            B[_n("wave", "wire", f"t{k}")] = {"op": f"wave@{k+1}", "inputs": [src]}
            src = _n("wave", "wire", f"t{k}") + ".out"
        B[_n("wave", "wire", f"y{k}")] = {"op": "x_of", "inputs": [src]}
        bout[f"y{k}"] = {"type": "dip64", "source": _n("wave", "wire", f"y{k}") + ".out"}
    mods[f"{root}/body"] = {"inputs": {"kick": "arrow64", "closed": "dip64"}, "nodes": B, "outputs": bout}

    # /fish/cord: send, carry, decode (one decode module used n times)
    send, carry, dec = (wants[f"/{root}/cord/{w}"] for w in ("send", "carry", "decode"))
    sl, dl = lines[send["_path"]], lines[dec["_path"]]
    G, Q = _param(send, "G"), int(_param(send, "quarter_ticks"))
    floor, win = _param(dec, "floor"), int(_param(dec, "window_ticks"))
    for need, ln in ((("delay", "product", "add"), sl), (("delay", "product", "mean", "divide"), dl)):
        missing = set(need) - _ops(ln)
        if missing:
            raise Gap(f"{ln['want']}: plan lacks ops {sorted(missing)} that this template uses")
    cordp = _by(lines[carry["_path"]], "part")[0]["id"]
    parts["carry"] = dict(kernel="strip", id=cordp, density=1)
    C = {}
    cq = delay(C, "@c", Q, _n("send", "delay", "cq"))
    C[_n("send", "product", "i")] = {"op": "times", "inputs": ["@s", "@c"]}
    C[_n("send", "product", "q")] = {"op": "times", "inputs": ["@v", cq]}
    tot = _dip_plus(C, _n("send", "product", "i") + ".out", _n("send", "product", "q") + ".out", _n("send", "add", "iq"))
    C[_n("send", "wire", "g")] = {"op": "scale_dip", "inputs": [tot, _lit(G)]}
    C[_n("send", "wire", "x")] = {"op": "dip_x", "inputs": [{"from": _n("send", "wire", "g") + ".out", "delay": 1}]}
    C[_n("carry", "part")] = {"op": "carry", "inputs": [_n("send", "wire", "x") + ".out"]}
    cout = {}
    for k in range(n):
        src = _n("carry", "part") + ".out"
        if k:
            C[_n("carry", "wire", f"t{k}")] = {"op": f"carry@{k+1}", "inputs": [src]}
            src = _n("carry", "wire", f"t{k}") + ".out"
        C[_n("carry", "wire", f"k{k}")] = {"op": "x_of", "inputs": [src]}
        C[f"decode{k}"] = {"use": f"{root}/cord/decode", "inputs": {"cord": _n("carry", "wire", f"k{k}") + ".out", "y": f"@y{k}"}}
        cout[f"s{k}"] = {"type": "dip64", "source": f"decode{k}.s"}
        cout[f"v{k}"] = {"type": "dip64", "source": f"decode{k}.v"}
    mods[f"{root}/cord"] = {"inputs": {"s": "dip64", "v": "dip64", "c": "dip64", **{f"y{k}": "dip64" for k in range(n)}},
                           "nodes": C, "outputs": cout}
    D = {}
    rs, rv = (sheet["scope"]["ports"][p]["range"] for p in ("s_k", "v_k"))
    s_out = _demod(D, "@cord", "@y", win, 0, G, floor, rs, "s")
    v_out = _demod(D, "@cord", "@y", win, Q, G, floor, rv, "v")
    mods[f"{root}/cord/decode"] = {"inputs": {"cord": "dip64", "y": "dip64"}, "nodes": D,
                                   "outputs": {"s": {"type": "dip64", "source": s_out}, "v": {"type": "dip64", "source": v_out}}}

    # /fish/joint: bend = AMP v y - GS s
    bend = wants[f"/{root}/joint/bend"]
    AMP, GS = _param(bend, "AMP"), _param(bend, "GS")
    J = {}
    J[_n("bend", "product", "vy")] = {"op": "times", "inputs": ["@v", "@y"]}
    J[_n("bend", "gain", "a")] = {"op": "scale_dip", "inputs": [_n("bend", "product", "vy") + ".out", _lit(AMP)]}
    J[_n("bend", "gain", "s")] = {"op": "scale_dip", "inputs": ["@s", _lit(-GS)]}
    b = _dip_plus(J, _n("bend", "gain", "a") + ".out", _n("bend", "gain", "s") + ".out", _n("bend", "add", "b"))
    mods[f"{root}/joint"] = {"inputs": {"s": "dip64", "v": "dip64", "y": "dip64"}, "nodes": J,
                             "outputs": {"bend": {"type": "dip64", "source": b}}}

    # the root wires the scopes
    R = {"body": {"use": f"{root}/body", "inputs": {"kick": "@kick", "closed": "@closed"}},
         "cord": {"use": f"{root}/cord", "inputs": {"s": "@s", "v": "@v", "c": "body.c",
                                                    **{f"y{k}": f"body.y{k}" for k in range(n)}}}}
    rout = {}
    for k in range(n):
        R[f"joint{k}"] = {"use": f"{root}/joint", "inputs": {"s": f"cord.s{k}", "v": f"cord.v{k}", "y": f"body.y{k}"}}
        rout[f"bend{k}"] = {"type": "dip64", "source": f"joint{k}.bend"}
    mods[root] = {"inputs": {**inputs, "kick": "arrow64", "closed": "dip64"}, "nodes": R, "outputs": rout}
    board = {"version": 1,
             "description": f"Lowered by volumes/lower.py from {plan.get('made_by', 'a plan')} (sheet {plan['sheet_sha256'][:12]}): "
                            f"\"{sheet['sentence']}\" Head lines not lowered: see gaps. kick/closed start the clock ring "
                            "as compose.Ring does (host-supplied start-up scaffold).",
             "parts": parts, "entry": root, "modules": mods}
    return board, gaps


def _demod(nodes, cord, ref, win, quarter, G, floor, rng, tag):
    want = "decode"
    r = ref
    if quarter:
        r = delay(nodes, ref, quarter, _n(want, "delay", f"{tag}q"))
    elif r.startswith("@"):
        r = ident(nodes, r, _n(want, "wire", f"{tag}r"))
    nodes[_n(want, "product", f"{tag}p")] = {"op": "times", "inputs": [cord, r]}
    nodes[_n(want, "product", f"{tag}q2")] = {"op": "times", "inputs": [r, r]}
    mp = moving_mean(nodes, _n(want, "product", f"{tag}p") + ".out", win, _n(want, "mean", f"{tag}p"))
    mq = moving_mean(nodes, _n(want, "product", f"{tag}q2") + ".out", win, _n(want, "mean", f"{tag}q"))
    nodes[_n(want, "divide", tag)] = {"op": "over", "inputs": [mp, mq, _lit(floor)]}
    nodes[_n(want, "divide", f"{tag}g")] = {"op": "scale_dip", "inputs": [_n(want, "divide", tag) + ".out", _lit(1/G)]}
    return clamp(nodes, _n(want, "divide", f"{tag}g") + ".out", rng[0], rng[1], _n(want, "wire", f"{tag}c"))


LABEL_OPS = {"product", "mean", "divide", "delay", "add", "gain", "threshold"}


def rederive(board):
    """The plan read back from a lowered board: want path -> {"parts": [...], "ops": [...]}."""
    import json
    from .strip import ASSEMBLIES
    out = {}
    for mpath, mod in board["modules"].items():
        for name, node in mod["nodes"].items():
            if "use" in node or "__" not in name:
                continue
            want, label = name.split("__")[:2]
            path = f"/{mpath}" if mpath.endswith(f"/{want}") else f"/{mpath}/{want}"
            row = out.setdefault(path, {"parts": set(), "ops": set()})
            if label == "part":
                pid = board["parts"][node["op"]]["id"]
                f = ASSEMBLIES/f"{pid}.json"
                if f.is_file():
                    spec = json.loads(f.read_bytes())
                    ids = [spec["part"]] if spec["kind"] == "ring" else [p for p, _ in spec["pieces"]]
                    if spec["kind"] == "chain" and pid.startswith("wrelay_cord"):
                        ids = [pid]    # the plan names this assembly itself
                    row["parts"].update(ids)
                else:
                    row["parts"].add(pid)
            elif label in LABEL_OPS:
                row["ops"].add(label)
    return {k: {"parts": sorted(v["parts"]), "ops": sorted(v["ops"])} for k, v in sorted(out.items())}


def plan_view(plan, skip=()):
    """The same view of the plan itself, for the round-trip comparison."""
    return {ln["want"]: {"parts": sorted(b["id"] for b in ln["by"] if b["kind"] == "part"),
                         "ops": sorted(b["op"] for b in ln["by"] if b["kind"] == "op")}
            for ln in sorted(plan["lines"], key=lambda x: x["want"]) if ln["want"] not in skip}

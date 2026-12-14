"""Run a wants sheet's clashes on a lowered board (the hive lesson: rerun every line's cases on any
change; agent_shelf/DESIGN.md, volumes/PLAN_ir.md). Behaviour is judged on the built board, never on a
trace recorded from it.

    python -m volumes.clash volumes/ladder/twowant2.sheet.json volumes/held/fish_twowant2.json

A clash runs when every situation value is a number on a port the board takes as input, or on an
internal port the board can be clamped at (CLAMPS: the node that carries the port becomes a held
input; a ring port is clamped on every element; an arrow value clamps its x, the only part the next
op reads). A ring port takes one value per element (a list as long as the ring) in a situation, and an expect
interval may be one [lo, hi] per element, so a mis-wired element cannot hide behind a shared value.
A situation holds its values from its tick on (0 before); "pulse": true sets them on that
tick only; "note" is a comment. Expect rows: {port, tick, case, interval}; {port, tick, differ: [a, b],
min_gap} (cases a and b at least min_gap apart); {port, case, flip: [t1, t2]} (the sign changes
between the two ticks); {port, case, element, arrive: [t1, t2], level} (the element first reaches
|x| >= level between t1 and t2: stage-4 time). Any row may name one ring `element`; otherwise a ring
port in `expect` must hold on every element. `reads` (sign | magnitude) is the sheet's note. Prose situations or rules are reported as not runnable (a
request to the sheet's author for a checkable form), never guessed. `shares[].keep_apart` pairs written
as "a = x, b = y" run too: the decoded ports must separate the two states.
"""
import argparse
from fractions import Fraction
import copy
import json
import math
import re
import sys
from pathlib import Path

from . import artifacts as api
from .mixed_board import MixedRunner

SETTLE = 80   # ticks a keep_apart probe runs before it is read (clock start + cord + one mean window)


def _wants(scope, path, out):
    for w in scope.get("wants", []):
        out[f"{path}/{w['id']}"] = (w, scope)
    for s in scope.get("scopes", []):
        _wants(s, f"{path}/{s['id']}", out)
    return out


def _ports(scope, out=None):
    out = {} if out is None else out
    out.update(scope.get("ports", {}))
    for s in scope.get("scopes", []):
        _ports(s, out)
    return out


def probe_board(board, probes):
    """The board with extra root outputs: probes = {name: "module path:source"} (source inside it)."""
    b = copy.deepcopy(board)
    root = b["entry"]
    for name, where in probes.items():
        where, _, comp = where.partition("@")   # "@x"/"@y": one component of an arrow; "@arrow": the arrow
        mpath, src = where.split(":")
        kind = "arrow64" if comp == "arrow" else "dip64"
        if comp in ("x", "y"):
            b["modules"][mpath]["nodes"][f"probe__{name}"] = {"op": f"{comp}_of", "inputs": [src]}
            src = f"probe__{name}.out"
        if mpath == root:
            b["modules"][root]["outputs"][name] = {"type": kind, "source": src}
            continue
        b["modules"][mpath]["outputs"][f"probe_{name}"] = {"type": kind, "source": src}
        user = next(n for n, node in b["modules"][root]["nodes"].items() if node.get("use") == mpath)
        b["modules"][root]["outputs"][name] = {"type": kind, "source": f"{user}.probe_{name}"}
    return b


def fish_probes(board):
    """readable ports of a lowered two-want fish (v1 send/carry/decode, v2 share_channel pass, or two
    cords); head_sig and cord_k exist only where one cord carries both wants"""
    cord = board["modules"]["fish/cord"]["nodes"]
    g = next((n for n in cord if n.endswith("__wire__g")), None)
    k = next((n for n, v in cord.items() if v.get("op") == "carry"), None)
    pr = dict({"c": "fish:body.c"},
              **{f"s_k{i}": f"fish:cord.s{i}" for i in range(12)}, **{f"v_k{i}": f"fish:cord.v{i}" for i in range(12)},
              **{f"y{i}": f"fish:body.y{i}" for i in range(12)}, **{f"bends{i}": f"fish:joint{i}.bend" for i in range(12)})
    if "head" in board["modules"]["fish"]["nodes"]:   # head lowered: s, v and the bearing arrow are internal
        loc = next(n for n, v in board["modules"]["fish/head"]["nodes"].items() if v.get("op") == "eye")
        pr.update({"s": "fish:head.s", "v": "fish:head.v", "bearing_x": f"fish/head:{loc}.out@x",
                   "bearing_y": f"fish/head:{loc}.out@y"})   # bearing is an arrow: read per component
    if g:
        pr["head_sig"] = f"fish/cord:{g}.out"
    if k:
        k = k.rsplit("__", 1)[0]
        pr.update({f"cord_k{i}": f"fish/cord:{k}__wire__k{i}.out" for i in range(12)})   # the raw cord as joint i hears it
    return pr


def fish_clamps(board):
    """internal ports a clash may set, and the node(s) that carry each"""
    pr = fish_probes(board)
    return {"c": ["fish/body:clock__wire__c.out"], **({"head_sig": [pr["head_sig"]]} if "head_sig" in pr else {}),
            "s_k": [f"fish:cord.s{i}" for i in range(12)], "v_k": [f"fish:cord.v{i}" for i in range(12)],
            "y": [f"fish:body.y{i}" for i in range(12)],
            **({"s": [pr["s"]], "v": [pr["v"]], "bearing": [pr["bearing_x"].rsplit("@", 1)[0] + "@arrow"]}
               if "s" in pr else {})}


def _swap(x, old, new):
    if x == old:
        return new
    if isinstance(x, list):
        return [_swap(v, old, new) for v in x]
    if isinstance(x, dict):
        return {k: _swap(v, old, new) for k, v in x.items()}
    return x


def clamp_board(board, clamps):
    """The board with each internal source replaced by a held root input: clamps = {input name:
    "module path:source"}. A node source becomes a pass-through of the input (so delayed reads of it
    still work); a submodule output is swapped, wherever the module reads it, for a pass-through node. What the
    clamped node computed stays on the board as an extra output, so upstream parts keep a live path."""
    b = copy.deepcopy(board)
    root, keep = b["entry"], {}
    for name, where in clamps.items():
        where, _, comp = where.partition("@")   # "@arrow": the clamped source is an arrow
        kind, tag = ("arrow64", "@arrow") if comp == "arrow" else ("dip64", "")
        mpath, src = where.split(":")
        mod = b["modules"][mpath]
        node, port = src.split(".")
        through = {"op": "scale" if comp == "arrow" else "scale_dip", "inputs": [f"@{name}", {"value": "1"}]}
        if node in mod["nodes"] and "use" not in mod["nodes"][node]:
            mod["nodes"][f"unclamped__{node}"] = mod["nodes"][node]   # kept live (read out) so parts upstream stay on a path
            mod["nodes"][node] = through
            keep[f"unclamped__{name}"] = f"{mpath}:unclamped__{node}.out{tag}"
        else:
            mod["nodes"] = {k: _swap(v, src, f"clamp__{name}.out") for k, v in mod["nodes"].items()}
            mod["outputs"] = _swap(mod["outputs"], src, f"clamp__{name}.out")
            mod["nodes"][f"clamp__{name}"] = through
            keep[f"unclamped__{name}"] = where + tag
        child = mpath
        while True:
            b["modules"][child]["inputs"][name] = kind
            if child == root:
                break
            parent = child.rsplit("/", 1)[0]
            for n in b["modules"][parent]["nodes"].values():
                if n.get("use") == child:
                    n["inputs"][name] = f"@{name}"
            child = parent
    return probe_board(b, keep)


def host(t):
    """the declared start-up scaffold: kick the clock ring for 8 ticks as compose.Ring does, then close it"""
    return dict(kick=[math.sin(math.pi*t/8), 0.] if t < 8 else [0., 0.], closed=float(t >= 8))


def run(board, values, ticks):
    r = MixedRunner(board)
    return [r.step({**values, **host(t)}) for t in range(ticks)]


def _key(e):
    """the probe an expect row reads: the port, or one component of an arrow port ("component": "x" | "y")"""
    return f"{e['port']}_{e['component']}" if "component" in e else e["port"]


def _read(row, port, size):
    return [row[f"{port}{k}"] for k in range(size)] if size else [row[port]]


def _sits(sit, ports, clamps):
    """situations -> ({clamp input or board input: per-case value function of t}, ports set)"""
    out = []
    for st in sit:
        t0, pulse, vals = st.get("tick", 0), st.get("pulse", False), {}
        for k, v in st.items():
            if k in ("tick", "pulse", "note"):
                continue
            code = (ports or {}).get(k, {}).get("code")
            names = ([f"{k}__{i}" for i in range(len(clamps[k]))] if k in clamps else
                     [f"{k}{i}" for i in range(ports[k]["size"])] if code == "ring" else [k])
            if code == "arrow" and k in clamps and all(c.endswith("@arrow") for c in clamps[k]):   # an arrow clamp takes [x, y]
                if not (isinstance(v, list) and len(v) == 2):
                    raise ValueError(f"situation {k}: an arrow port takes [x, y]")
                for n in names:
                    vals[n] = [float(v[0]), float(v[1])]
                continue
            ring = isinstance(v, list) and code == "ring"
            if ring:   # one value per element, so a mis-wired element can show (L56)
                if len(v) != len(names):
                    raise ValueError(f"situation {k}: {len(v)} values for {len(names)} elements")
                for n, x in zip(names, v):
                    vals[n] = float(x)
                continue
            x = float(v[0] if isinstance(v, list) else v)   # an arrow clamps its x
            for n in names:
                vals[n] = x
        out.append((t0, pulse, vals))
    return out


def _run_case(built, inputs, case, T):
    t0, pulse, vals = case
    rows = []
    r = MixedRunner(built)
    kinds = {k: kind for k, (_, kind) in built["program"]["inputs"].items()}
    zero = lambda k: [0., 0.] if kinds.get(k) == "arrow64" else 0.
    for t in range(T):
        on = t == t0 if pulse else t >= t0
        row = {k: zero(k) for k in inputs}
        row.update({k: (v if on else zero(k)) for k, v in vals.items()})
        rows.append(r.step({**row, **host(t)}))
    return rows


def clashes(sheet, board, probes=None, clamps=None):
    """[{want, status: pass|fail|not runnable, why, worst}] for every want in the sheet."""
    probes = fish_probes(board) if probes is None else probes
    clamps = fish_clamps(board) if clamps is None else clamps
    pb = probe_board(board, probes)
    inputs0 = set(pb["modules"][pb["entry"]]["inputs"]) - {"kick", "closed"}
    ports = _ports(sheet["scope"])
    out = []
    for path, (w, _) in _wants(sheet["scope"], "/" + sheet["scope"]["id"], {}).items():
        sit, exp = w["clash"]["situations"], w["clash"]["expect"]
        bad = [k for s in sit for k, v in s.items() if k not in ("tick", "pulse", "note") and (
            not isinstance(v if not isinstance(v, list) else v[0], (int, float)) or
            (k not in inputs0 and f"{k}0" not in inputs0 and k not in clamps) or
            (k in clamps and all(c.endswith("@arrow") for c in clamps[k]) and
             not (isinstance(v, list) and len(v) == 2)))]   # an arrow on the board set by a dip on the sheet
        unread = [_key(e) for e in exp if _key(e) not in probes and f"{_key(e)}0" not in probes]
        if bad or unread:
            out.append(dict(want=path, status="not runnable",
                            why=f"situation sets {sorted(set(bad))} (not numeric, or not a board input or clamp)" if bad else
                                f"port {sorted(set(unread))} is not readable on the board"))
            continue
        used = sorted({k for s in sit for k in s if k in clamps and k not in inputs0})
        cb = clamp_board(pb, {f"{k}__{i}": src for k in used for i, src in enumerate(clamps[k])})
        built = api.build(cb)["payload"]["board"]
        inputs = set(cb["modules"][cb["entry"]]["inputs"]) - {"kick", "closed"}
        T = max(2*e["arrive"][1] if "arrive" in e else max(e.get("flip", [e.get("tick", 0)])) for e in exp) + 1
        # (an arrive row runs to twice its window, so a late arrival is reported, not just missed)
        runs = [_run_case(built, inputs, c, T) for c in _sits(sit, ports, clamps)]
        ok, worst = True, []
        for e in exp:
            size = ports[e["port"]].get("size", 0)

            def rd(case, t, e=e, size=size):
                v = _read(runs[case][t], _key(e), size)
                return [v[e["element"]]] if "element" in e else v   # one named joint of a ring
            if "arrive" in e:
                t1, t2 = e["arrive"]
                seq = [abs(rd(e.get("case", 0), t)[0]) for t in range(T)]
                first = next((t for t, x in enumerate(seq) if x >= e["level"]), None)
                ok &= first is not None and t1 <= first <= t2
                worst.append(dict(first=first, window=[t1, t2]))
            elif "interval" in e:
                vals = rd(e["case"], e["tick"])
                iv = e["interval"]
                per = iv if isinstance(iv[0], list) else [iv]*len(vals)   # per-element intervals on a ring
                if len(per) != len(vals):
                    raise ValueError(f"{path}: {len(per)} intervals for {len(vals)} elements of {e['port']}")
                ok &= all(lo <= x <= hi for x, (lo, hi) in zip(vals, per))
                worst.append([round(min(vals), 4), round(max(vals), 4)])
            elif "differ" in e:
                a, b = (rd(c, e["tick"]) for c in e["differ"])
                gaps = [abs(x - y) for x, y in zip(a, b)]
                ok &= min(gaps) >= e["min_gap"]
                worst.append(dict(gap_min=round(min(gaps), 4), gaps=[round(g, 3) for g in gaps]) if size else
                             dict(gap=round(gaps[0], 4)))
            elif "flip" in e:
                t1, t2 = e["flip"]
                x1, x2 = (rd(e.get("case", 0), t) for t in (t1, t2))
                flips = [p*q < 0 for p, q in zip(x1, x2)]
                ok &= all(flips)
                worst.append(dict(at=[t1, t2], x=[[round(v, 4) for v in x1], [round(v, 4) for v in x2]]))
            else:
                raise ValueError(f"{path}: unknown expect row {e}")
        out.append(dict(want=path, status="pass" if ok else "fail", ranges=worst))
    held = {k: v[0] for k, v in clamps.items() if k in ("s", "v") and k not in inputs0 and len(v) == 1}
    cb = clamp_board(pb, held) if held else pb   # a lowered head: the carried wants are set at its outputs
    built = api.build(cb)["payload"]["board"]
    out += keep_apart(sheet, built, set(cb["modules"][cb["entry"]]["inputs"]) - {"kick", "closed"})
    return out


def _state(text):
    return {k.strip(): float(v) for k, v in re.findall(r"(\w+)\s*=\s*([-+.\d]+)", text)}


def keep_apart(sheet, built, inputs=("s", "v")):
    """each shares[].keep_apart pair: both states run SETTLE ticks; every carried port's decoded copy
    (port_k) must differ between them by at least half the difference written in the states"""
    rows = []
    ports = _ports(sheet["scope"])

    def scopes(s):
        yield s
        for c in s.get("scopes", []):
            yield from scopes(c)
    for sc in scopes(sheet["scope"]):
        for share in sc.get("shares", []):
            for a, b in share["keep_apart"]:
                sa, sb = _state(a), _state(b)
                ra, rb = (run(built, {**{k: 0. for k in inputs}, **st}, SETTLE)[-1] for st in (sa, sb))
                need, ok, got = {}, True, {}
                for p in share["carries"]:
                    dp = abs(sa.get(p, 0.) - sb.get(p, 0.))
                    if not dp:
                        continue
                    size = ports[f"{p}_k"].get("size", 0)
                    d = [abs(x - y) for x, y in zip(_read(ra, f"{p}_k", size), _read(rb, f"{p}_k", size))]
                    got[p] = round(min(d), 4)
                    need[p] = dp/2
                    ok &= min(d) >= dp/2
                rows.append(dict(want=f"share {share['channel']}: {a} | {b}", status="pass" if ok else "fail",
                                 separation=got, bar={k: round(v, 4) for k, v in need.items()}))
    return rows


def _group(name):
    """want__label__tag with the copy number dropped (moving-mean taps a1..a16 are one group)"""
    return "__".join(name.split("__")[:3]).rstrip("0123456789") if "__" in name else name.rstrip("0123456789")


def mutants(board):
    """standard wrong builds generated from the board's structure (report-only, the hive lesson that a
    suite is judged by the wrong builds it kills): per node group (<want>__<label>__<tag>) the first literal
    negated and doubled and the first delayed link set to 0 and +1; per family of indexed uses (joint0..)
    the middle member's same-typed inputs swapped and its indexed inputs read from the next index."""
    out = []
    for mpath, mod in board["modules"].items():
        seen_lit, seen_del = set(), set()
        for name, node in mod["nodes"].items():
            ins = node.get("inputs")
            if not isinstance(ins, list):
                continue
            g = _group(name)
            for i, x in enumerate(ins):
                if isinstance(x, dict) and "value" in x and g not in seen_lit:
                    seen_lit.add(g)
                    v = Fraction(x["value"])
                    for tag, nv in (("negated", -v), ("doubled", 2*v)):
                        if nv != v:
                            out.append((f"{mpath}:{name} literal {x['value']} {tag}", mpath, name, i, {"value": str(nv)}))
                if isinstance(x, dict) and "delay" in x and g not in seen_del:
                    seen_del.add(g)
                    for nd in sorted({0, x["delay"] + 1} - {x["delay"]}):
                        out.append((f"{mpath}:{name} delay {x['delay']} -> {nd}", mpath, name, i, dict(x, delay=nd)))
        fams = {}
        for name, node in mod["nodes"].items():
            if "use" in node and name[-1:].isdigit():
                fams.setdefault(name.rstrip("0123456789"), []).append(int(name[len(name.rstrip("0123456789")):]))
        for fam, ks in fams.items():
            k = sorted(ks)[len(ks)//2]
            name = f"{fam}{k}"
            ins = mod["nodes"][name]["inputs"]
            child = board["modules"][mod["nodes"][name]["use"]]["inputs"]
            keys = sorted(ins)
            for i, a in enumerate(keys):
                for b in keys[i+1:]:
                    if child[a] == child[b]:
                        out.append((f"{mpath}:{name} inputs {a} and {b} swapped", mpath, name, "swap", (a, b)))
            for key, src in ins.items():
                nxt = re.sub(rf"(?<!\d){k}(?=(\.|$))", str(k + 1 if k + 1 in ks else k - 1), src)
                if nxt != src:
                    out.append((f"{mpath}:{name}.{key} reads {nxt} instead of {src}", mpath, name, key, nxt))
    return out


def _apply(board, m):
    _, mpath, name, where, what = m
    b = copy.deepcopy(board)
    node = b["modules"][mpath]["nodes"][name]
    if where == "swap":
        x, y = what
        node["inputs"][x], node["inputs"][y] = node["inputs"][y], node["inputs"][x]
    else:
        node["inputs"][where] = what
    return b


def mutation_report(sheet, board, limit=None, log=None):
    """{mutant: [wants whose clash failed]}; an empty list is a survivor (a wrong build no row tells apart)"""
    rows = {}
    for m in mutants(board)[:limit]:
        try:
            r = clashes(sheet, _apply(board, m))
        except Exception as err:      # a mutant the compiler refuses is not a test of the sheet
            rows[m[0]] = f"refused: {str(err)[:80]}"
            continue
        rows[m[0]] = [x["want"] for x in r if x["status"] == "fail"]
        if log:
            log(f"{'killed' if rows[m[0]] else 'SURVIVED':9} {m[0]}  {rows[m[0]] or ''}")
    return rows


def main(argv=None):
    cli = argparse.ArgumentParser(prog="python -m volumes.clash", description=__doc__,
                                  formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument("sheet")
    cli.add_argument("board")
    cli.add_argument("--mutants", action="store_true", help="report which standard wrong builds the clashes kill")
    cli.add_argument("--max", type=int, default=None, help="at most this many mutants")
    a = cli.parse_args(argv)
    if a.mutants:
        rep = mutation_report(json.loads(Path(a.sheet).read_bytes()), json.loads(Path(a.board).read_bytes()),
                              a.max, log=lambda t: print(t, flush=True))
        tried = {k: v for k, v in rep.items() if isinstance(v, list)}
        live = [k for k, v in tried.items() if not v]
        per = {}
        for v in tried.values():
            for w in v:
                per[w] = per.get(w, 0) + 1
        print(f"\nkilled {len(tried) - len(live)} of {len(tried)} ({len(rep) - len(tried)} refused by the compiler)")
        for w, n in sorted(per.items()):
            print(f"  {w:40} kills {n}")
        for k in live:
            print(f"question for the sheet: which clash tells apart a build where {k}?")
        return 0
    rows = clashes(json.loads(Path(a.sheet).read_bytes()), json.loads(Path(a.board).read_bytes()))
    for r in rows:
        print(f"{r['status']:13} {r['want']:40} {r.get('why') or r.get('ranges') or r.get('separation')}")
    return int(any(r["status"] == "fail" for r in rows))


if __name__ == "__main__":
    sys.exit(main())

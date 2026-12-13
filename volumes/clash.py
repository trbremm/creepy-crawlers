"""Run a wants sheet's clashes on a lowered board (the hive lesson: rerun every line's cases on any
change; agent_shelf/DESIGN.md, volumes/PLAN_ir.md). Behaviour is judged on the built board, never on a
trace recorded from it.

    python -m volumes.clash volumes/ladder/twowant.sheet.json volumes/held/fish_twowant.json

A clash runs when every situation value is a number on a port the board takes as input; a ring port
in `expect` must hold on every element. Prose situations or rules are reported as not runnable (a
request to the sheet's author for a checkable form), never guessed. `shares[].keep_apart` pairs written
as "a = x, b = y" run too: the decoded ports must separate the two states.
"""
import argparse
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
        mpath, src = where.split(":")
        if mpath == root:
            b["modules"][root]["outputs"][name] = {"type": "dip64", "source": src}
            continue
        b["modules"][mpath]["outputs"][f"probe_{name}"] = {"type": "dip64", "source": src}
        user = next(n for n, node in b["modules"][root]["nodes"].items() if node.get("use") == mpath)
        b["modules"][root]["outputs"][name] = {"type": "dip64", "source": f"{user}.probe_{name}"}
    return b


FISH_PROBES = dict(
    {"head_sig": "fish/cord:send__wire__g.out", "c": "fish:body.c"},
    **{f"s_k{k}": f"fish:cord.s{k}" for k in range(12)}, **{f"v_k{k}": f"fish:cord.v{k}" for k in range(12)},
    **{f"y{k}": f"fish:body.y{k}" for k in range(12)}, **{f"bends{k}": f"fish:joint{k}.bend" for k in range(12)})


def host(t):
    """the declared start-up scaffold: kick the clock ring for 8 ticks as compose.Ring does, then close it"""
    return dict(kick=[math.sin(math.pi*t/8), 0.] if t < 8 else [0., 0.], closed=float(t >= 8))


def run(board, values, ticks):
    r = MixedRunner(board)
    return [r.step({**values, **host(t)}) for t in range(ticks)]


def _read(row, port, size):
    return [row[f"{port}{k}"] for k in range(size)] if size else [row[port]]


def clashes(sheet, board, probes=FISH_PROBES):
    """[{want, status: pass|fail|not runnable, why, worst}] for every want in the sheet."""
    pb = probe_board(board, probes)
    built = api.build(pb)["payload"]["board"]
    inputs = set(pb["modules"][pb["entry"]]["inputs"])
    ports = _ports(sheet["scope"])
    out = []
    for path, (w, _) in _wants(sheet["scope"], "/" + sheet["scope"]["id"], {}).items():
        sit, exp = w["clash"]["situations"], w["clash"]["expect"]
        bad = [k for s in sit for k, v in s.items() if k != "tick" and (not isinstance(v, (int, float)) or k not in inputs)]
        unread = [e["port"] for e in exp if e["port"] not in probes and f"{e['port']}0" not in probes]
        if bad or unread:
            out.append(dict(want=path, status="not runnable",
                            why=f"situation sets {sorted(set(bad))} (not numeric board inputs)" if bad else
                                f"port {sorted(set(unread))} is not readable on the board"))
            continue
        T = max(e["tick"] for e in exp) + 1
        runs = [run(built, {k: float(v) for k, v in s.items() if k != "tick"}, T) for s in sit]
        ok, worst = True, []
        for e in exp:
            vals = _read(runs[e["case"]][e["tick"]], e["port"], ports[e["port"]].get("size", 0))
            lo, hi = e["interval"]
            ok &= all(lo <= x <= hi for x in vals)
            worst.append([round(min(vals), 4), round(max(vals), 4)])
        out.append(dict(want=path, status="pass" if ok else "fail", ranges=worst))
    out += keep_apart(sheet, built)
    return out


def _state(text):
    return {k.strip(): float(v) for k, v in re.findall(r"(\w+)\s*=\s*([-+.\d]+)", text)}


def keep_apart(sheet, built):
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
                ra, rb = run(built, sa, SETTLE)[-1], run(built, sb, SETTLE)[-1]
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


def main(argv=None):
    cli = argparse.ArgumentParser(prog="python -m volumes.clash", description=__doc__,
                                  formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument("sheet")
    cli.add_argument("board")
    a = cli.parse_args(argv)
    rows = clashes(json.loads(Path(a.sheet).read_bytes()), json.loads(Path(a.board).read_bytes()))
    for r in rows:
        print(f"{r['status']:13} {r['want']:40} {r.get('why') or r.get('ranges') or r.get('separation')}")
    return int(any(r["status"] == "fail" for r in rows))


if __name__ == "__main__":
    sys.exit(main())

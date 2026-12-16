"""The language ladder, layers 2 and 3: wants sheets and capability plans (volumes/PLAN_ir.md, "From a sentence to a board").

    python -m volumes.ladder check volumes/ladder/twowant2.sheet.json volumes/ladder/twowant2.plan.json
    python -m volumes.ladder canon <file>        # rewrite in canonical form (sorted keys, indent 1)

Layer 2, the wants sheet, says what the creature must do, with no part names. Layer 3, the capability plan, names
the shelf part, geometry op, scaffold or gap that serves each want line. Lowering layer 3 to a wiring file
(layer 4) lives in the compiler. This module only parses and checks; it refuses rather than guesses.
Lessons from the hive research (agent_shelf/DESIGN.md) are rules here: every line carries an acceptance clash and
two paraphrases, ports carry role, sign and time, every shared channel names two states it must keep apart, and
alternatives that still fit become questions for the owner.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

from . import door as D, shelves as S

ROLES = ("sense", "need", "act", "internal")
CODES = ("dip", "arrow", "whole", "ring", "flag")
# Function vocabulary of the sheet -> shelf jobs that may serve it, and ops (no weights) that may serve it.
READS = ("sign", "magnitude")
FUNCTIONS = {
    "relay": dict(jobs=("relay",), ops=()),
    "oscillate": dict(jobs=("invert", "timer"), ops=()),
    "travel_wave": dict(jobs=("body", "bendcord"), ops=()),
    "locate": dict(jobs=("bearing", "range"), ops=()),
    "turn_toward": dict(jobs=("steer", "seek"), ops=()),
    "add": dict(jobs=("sum",), ops=("add",)),
    "multiply": dict(jobs=("mult",), ops=("product",)),
    "hold": dict(jobs=("hold", "bit"), ops=()),
    "choose": dict(jobs=("gate_flee", "gate_rest", "select", "choose", "commit"), ops=()),
    "want_level": dict(jobs=("gate_flee", "gate_rest"), ops=("threshold",)),
    "modulate": dict(jobs=(), ops=("product", "delay", "add", "gain")),
    "demodulate": dict(jobs=(), ops=("product", "mean", "divide", "delay")),
    "mix": dict(jobs=("sum", "mult"), ops=("gain", "add", "product")),
}
OP_KINDS = ("geometry", "hand rule")
# Optimisation passes a plan may apply across want lines (owner 12-13: "the cord will probably belong to an
# optimization pass"). A pass serves several lines at once; the lines' own clashes are what it must still pass.
PASSES = {
    "share_channel": dict(jobs=("relay",), ops=("product", "delay", "add", "gain", "mean", "divide"),
                          serves=("relay",)),
}


def canon(value):
    return json.dumps(value, sort_keys=True, indent=1, ensure_ascii=False, allow_nan=False) + "\n"


def sha(value):
    return hashlib.sha256(canon(value).encode()).hexdigest()


def need(cond, errors, message):
    if not cond:
        errors.append(message)


def check_port(name, p, where, errors):
    label = f"{where} port {name}"
    if not isinstance(p, dict):
        errors.append(f"{label}: expected an object"); return
    need(p.get("role") in ROLES, errors, f"{label}: role must be one of {ROLES}")
    need(p.get("code") in CODES, errors, f"{label}: code must be one of {CODES}")
    need(isinstance(p.get("sign"), str) and p["sign"].strip(), errors, f"{label}: sign convention missing (what + means)")
    r = p.get("range")
    need(isinstance(r, list) and len(r) == 2 and all(isinstance(v, (int, float)) for v in r) and r[0] < r[1],
         errors, f"{label}: range [lo, hi] missing")
    need(isinstance(p.get("tick_ms"), (int, float)) and p["tick_ms"] > 0, errors, f"{label}: tick_ms missing")
    if p.get("code") == "ring":
        need(isinstance(p.get("size"), int) and p["size"] > 0, errors, f"{label}: a ring port needs its size")


def walk(scope, path, visible, errors, out):
    """Collect want lines as {"<path>/<id>": line}; check ports, references, clashes, paraphrases, shares."""
    sid = scope.get("id")
    need(isinstance(sid, str) and sid, errors, f"{path or '/'}: scope without id")
    here = f"{path}/{sid}"
    ports = scope.get("ports", {})
    for name, p in ports.items():
        check_port(name, p, here, errors)
    seen = {**visible, **ports}
    for line in scope.get("wants", []):
        lid = f"{here}/{line.get('id')}"
        need(line.get("id"), errors, f"{here}: want line without id")
        need(lid not in out, errors, f"{lid}: duplicate want")
        out[lid] = line
        need(line.get("does") in FUNCTIONS, errors, f"{lid}: does must be one of {sorted(FUNCTIONS)}")
        for key in ("senses", "needs", "acts"):
            for port in line.get(key, []):
                need(port in seen, errors, f"{lid}: unknown port {port!r} in {key}")
        need(line.get("acts"), errors, f"{lid}: a want must act on a port")
        clash = line.get("clash") or {}
        need(clash.get("situations") and clash.get("expect") and clash.get("rules_out"), errors,
             f"{lid}: clash needs situations, expect (port, tick, interval) and rules_out")
        n_cases = len(clash.get("situations", []))
        for st in clash.get("situations", []):
            for k, v in st.items():
                code = seen.get(k, {}).get("code")
                if isinstance(v, list) and code == "ring":
                    need(len(v) == seen[k].get("size"), errors, f"{lid}: situation {k} needs one value per element")
                if isinstance(v, list) and code == "arrow":
                    need(len(v) == 2, errors, f"{lid}: situation {k} is an arrow [x, y]")
        for e in clash.get("expect", []):
            need(e.get("port") in seen, errors, f"{lid}: expect row on unknown port {e.get('port')!r}")
            if "component" in e:     # one component of an arrow port: x (ahead, the phase's real part) or y (side)
                need(seen.get(e.get("port"), {}).get("code") == "arrow" and e["component"] in ("x", "y"), errors,
                     f"{lid}: component x or y reads one part of an arrow port")
            if "element" in e:       # one element of a ring port (a joint), not every element
                need(isinstance(e["element"], int) and e["element"] >= 0, errors, f"{lid}: element is a ring index")
            if "interval" in e:      # the port lies in [lo, hi] at tick, in one case
                iv = e["interval"]   # one [lo, hi], or one [lo, hi] per ring element (clash.py, PR 311)
                pairs = iv if iv and isinstance(iv[0], list) else [iv]
                ok = (isinstance(e.get("tick"), int) and all(len(q) == 2 and q[0] <= q[1] for q in pairs)
                      and e.get("case", 0) < n_cases)
                need(e.get("reads") in READS, errors,
                     f"{lid}: an interval says what it reads: 'sign' (only the side) or 'magnitude' (the size too); "
                     "a sign-only interval lets a halved gain through (volumes/RESEARCH_hive_for_ir.md)")
            elif "arrive" in e:      # element first reaches |x| >= level between ticks t1 and t2 (stage-4 time)
                ring = seen.get(e.get("port"), {}).get("code") == "ring"
                ok = (len(e["arrive"]) == 2 and e["arrive"][0] <= e["arrive"][1]
                      and (isinstance(e.get("element"), int) or not ring)
                      and isinstance(e.get("level"), (int, float)) and e.get("case", 0) < n_cases)
            elif "differ" in e:      # two cases must differ by at least min_gap at tick (catches merged readings)
                ok = (isinstance(e.get("tick"), int) and len(e["differ"]) == 2 and max(e["differ"]) < n_cases
                      and isinstance(e.get("min_gap"), (int, float)))
            elif "flip" in e:        # x of the port changes sign between the two ticks
                ok = len(e["flip"]) == 2 and e["flip"][0] < e["flip"][1]
            else:
                ok = False
            need(ok, errors, f"{lid}: expect rows are interval (port, tick, interval, case, reads), differ (port, "
                             "tick, differ [a, b], min_gap), flip (port, flip [t1, t2]) or arrive (port, element, "
                             "arrive [t1, t2], level, case)")
        para = line.get("paraphrases") or {}
        need(para.get("keep") and para.get("change"), errors,
             f"{lid}: paraphrases need one that keeps the action and a near neighbour that changes it")
    for share in scope.get("shares", []):
        cid = f"{here}/{share.get('channel')}"
        need(len(share.get("carries", [])) >= 2, errors, f"{cid}: a shared channel carries two or more signals")
        need(share.get("keep_apart") and all(len(pair) == 2 for pair in share["keep_apart"]), errors,
             f"{cid}: name the pairs of states the channel must keep apart")
    for child in scope.get("scopes", []):
        walk(child, here, seen, errors, out)


def check_sheet(sheet):
    errors, lines = [], {}
    need(sheet.get("format") == "wants-sheet" and sheet.get("version") == 1, errors, "expected wants-sheet version 1")
    need(isinstance(sheet.get("sentence"), str) and sheet["sentence"], errors, "keep the original sentence")
    for pref in sheet.get("preferences", []):
        need(pref.get("text") and pref.get("kind") in ("preference", "experimental condition"), errors,
             "a preference names its text and kind (preference or experimental condition)")
    need(sheet.get("written_by"), errors, "written_by: who wrote the sheet (<agent>:<session> or owner)")
    judge = str(sheet.get("judged_by") or "")
    need(judge, errors, "judged_by: who checked the clashes (a second reader or the owner), or 'pending'")
    need(judge.startswith("pending") or judge.split()[0] != sheet.get("written_by"), errors,
         "judged_by: the sheet's own author cannot judge it (a verdict under the author's label does not count)")
    walk(sheet.get("scope", {}), "", {}, errors, lines)
    return errors, lines


def part_record(pid):
    meta = S.PARTS/(pid+".json")
    if meta.is_file():
        m = json.loads(meta.read_bytes())
        return dict(job=m.get("job"), made_of=S.made_of(m), pieces=[pid])
    assembly = S.ROOT/"volumes/assemblies"/(pid+".json")
    if assembly.is_file():
        a = json.loads(assembly.read_bytes())
        pieces = sorted({p.removesuffix("@1x") for p, _ in a.get("pieces", [])})
        jobs = {json.loads((S.PARTS/(p+".json")).read_bytes()).get("job") for p in pieces if (S.PARTS/(p+".json")).is_file()}
        return dict(job=jobs.pop() if len(jobs) == 1 else None, made_of="volume", pieces=pieces)
    return None


def check_plan(plan, sheet, lines):
    errors, warnings = [], []
    need(plan.get("format") == "capability-plan" and plan.get("version") == 1, errors, "expected capability-plan version 1")
    need(plan.get("sheet_sha256") == sha(sheet), errors, "plan was made for another version of the sheet (sheet_sha256)")
    covered = {}
    passes = {p.get("id"): p for p in plan.get("passes", [])}
    for row in plan.get("lines", []):
        want = row.get("want")
        need(want in lines, errors, f"plan line for unknown want {want!r}")
        need(want not in covered, errors, f"{want}: covered twice")
        covered[want] = row
        does = lines.get(want, {}).get("does")
        allowed = FUNCTIONS.get(does, dict(jobs=(), ops=()))
        need(row.get("by"), errors, f"{want}: say what serves it (part, op, pass or gap)")
        for by in row.get("by", []):
            if by.get("kind") == "pass":
                p = passes.get(by.get("id"))
                need(p is not None and want in p.get("serves", []), errors,
                     f"{want}: pass {by.get('id')!r} not found or does not list this want")
                continue
            warnings += check_by(by, want, allowed, does, errors)
    for pid, p in passes.items():
        rule = PASSES.get(p.get("pass"))
        need(rule is not None, errors, f"pass {pid}: unknown pass {p.get('pass')!r}; known {sorted(PASSES)}")
        if not rule:
            continue
        need(len(p.get("serves", [])) >= 2, errors, f"pass {pid}: a pass serves two or more want lines")
        for w in p.get("serves", []):
            need(lines.get(w, {}).get("does") in rule["serves"], errors, f"pass {pid}: cannot serve {w}")
        need(p.get("must_keep_apart"), errors, f"pass {pid}: say which clashes prove it keeps the wants apart")
        for by in p.get("by", []):
            warnings += check_by(by, f"pass {pid}", rule, p.get("pass"), errors)
    for want in lines:
        need(want in covered, errors, f"{want}: not covered by the plan")
    return errors, warnings, score(plan, lines)


# A range adapter scales a want into the range a part was schooled on and back out ("where": "in" | "out").
# Any line may carry one, as a hand rule naming what retires it (the fish's relay cords: compiler thread 12-13,
# v = 1.0 is twice the relay family's schooled |x| ~ .48 and arrives as .70 without halving in, doubling out).
RANGE_ADAPTERS = ("gain",)


def check_by(by, want, allowed, does, errors):
    warnings = []
    kind = by.get("kind")
    if kind == "part":
        rec = part_record(by.get("id", ""))
        need(rec is not None, errors, f"{want}: no shelf part or assembly {by.get('id')!r}")
        if rec:
            need(rec["job"] in allowed["jobs"], errors,
                 f"{want}: {by['id']} does job {rec['job']!r}, not one that serves {does!r} {allowed['jobs']}")
            need(isinstance(by.get("density"), (int, float)), errors, f"{want}: {by['id']} needs a density")
            warnings += [f"{want}: {w}" for w in D.board_warnings(
                {"parts": {by["id"]: dict(kernel="strip", id=by["id"], density=by.get("density"))}})]
    elif kind == "op":
        adapter = by.get("op") in RANGE_ADAPTERS and by.get("where") in ("in", "out")
        need(by.get("op") in allowed["ops"] or adapter, errors, f"{want}: op {by.get('op')!r} does not serve {does!r}")
        need(by.get("made_of") in OP_KINDS, errors, f"{want}: op made_of must be one of {OP_KINDS}")
        if by.get("made_of") == "hand rule":
            need(by.get("retire"), errors, f"{want}: a hand-rule scaffold says what evidence retires it")
    elif kind == "gap":
        need(by.get("order"), errors, f"{want}: a gap is a work order (port, range, density bar)")
    else:
        errors.append(f"{want}: kind must be part, op, pass or gap")
    return warnings


def score(plan, lines):
    parts, ops, hand, gaps = set(), 0, 0, 0
    entries = [by for row in plan.get("lines", []) for by in row.get("by", [])]
    entries += [by for p in plan.get("passes", []) for by in p.get("by", [])]
    for by in entries:
        if by.get("kind") == "part":
            rec = part_record(by.get("id", ""))
            parts.update(rec["pieces"] if rec else [by.get("id")])
        elif by.get("kind") == "op":
            ops += 1
            hand += by.get("made_of") == "hand rule"
        elif by.get("kind") == "gap":
            gaps += 1
    served = len(parts) + ops + gaps
    return dict(wants=len(lines), distinct_checkpoints=len(parts), ops=ops, hand_rules=hand, gaps=gaps,
                volume_share=f"{len(parts)} of {served}", alternatives=len(plan.get("alternatives", [])),
                passes=len(plan.get("passes", [])), open_questions=len(plan.get("open_questions", [])))


LOWERING_MISSING = ("kernel", "op")


def check_gaps(gaps, lines):
    """Gaps the lowering emits next to a board: [{want, missing: kernel|op, name, why}]. Each becomes a work order."""
    errors, orders = [], []
    for g in gaps:
        want = g.get("want")
        need(want in lines, errors, f"lowering gap for unknown want {want!r}")
        need(g.get("missing") in LOWERING_MISSING, errors, f"{want}: missing must be one of {LOWERING_MISSING}")
        need(g.get("name") and g.get("why"), errors, f"{want}: a lowering gap names what is missing and why")
        line = lines.get(want, {})
        ports = ", ".join(line.get("senses", []) + ["->"] + line.get("acts", []))
        orders.append(f"compiler work order: {g.get('missing')} {g.get('name')!r} for {want} ({ports}): {g.get('why')}")
    return errors, orders


def check_round_trip(board, plan, lines, gaps=()):
    """Layer 4 read back against layer 3: every want is either lowered (same parts and ops as the plan) or a named
    lowering gap. Uses the compiler's re-derivation (volumes/lower.py)."""
    from .lower import rederive, plan_view
    errors = []
    gapped = {g.get("want") for g in gaps}
    got, want = rederive(board), plan_view(plan, skip=gapped)
    via_pass = {w: "pass:" + by["id"] for row in plan.get("lines", []) for by in row.get("by", [])
                if by.get("kind") == "pass" for w in [row["want"]]}
    for w in sorted(lines):
        key = via_pass.get(w, w)
        if w in gapped:
            need(key not in got, errors, f"{w}: listed as a lowering gap but also found in the board")
        elif key not in got:
            errors.append(f"{w}: neither lowered nor listed as a gap")
    for key in sorted(set(got) | {k for k in want if k not in gapped}):
        need(got.get(key) == want.get(key), errors, f"{key}: board {got.get(key)} differs from plan {want.get(key)}")
    return errors


def main(argv=None):
    cli = argparse.ArgumentParser(prog="python -m volumes.ladder", description=__doc__,
                                  formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = cli.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check"); c.add_argument("sheet", type=Path); c.add_argument("plan", type=Path, nargs="?")
    c.add_argument("--gaps", type=Path, help="Lowering gaps JSON the compiler wrote next to the board")
    c.add_argument("--board", type=Path, help="Lowered wiring file: check the round trip against the plan")
    k = sub.add_parser("canon"); k.add_argument("file", type=Path)
    a = cli.parse_args(argv)
    if a.cmd == "canon":
        a.file.write_text(canon(json.loads(a.file.read_text(encoding="utf-8"))), encoding="utf-8", newline="\n")
        return 0
    sheet = json.loads(a.sheet.read_text(encoding="utf-8"))
    errors, lines = check_sheet(sheet)
    if a.sheet.read_text(encoding="utf-8") != canon(sheet):
        errors.append(f"{a.sheet}: not in canonical form (python -m volumes.ladder canon)")
    rows = [e for line in lines.values() for e in (line.get("clash") or {}).get("expect", []) if "interval" in e]
    print(f"sheet {a.sheet}: {len(lines)} want lines, sha256 {sha(sheet)[:12]}, "
          f"{sum(e.get('reads') == 'sign' for e in rows)} of {len(rows)} intervals read only the sign")
    if a.plan:
        plan = json.loads(a.plan.read_text(encoding="utf-8"))
        e2, warnings, sc = check_plan(plan, sheet, lines)
        errors += e2
        print("plan score:", ", ".join(f"{k} {v}" for k, v in sc.items()))
        for w in warnings:
            print("door warning:", w)
    if a.board:
        gaps = json.loads(a.gaps.read_text(encoding="utf-8")) if a.gaps else []
        e4 = check_round_trip(json.loads(a.board.read_text(encoding="utf-8")), plan, lines, gaps)
        print(f"round trip {a.board}: {len(lines) - len(gaps)} lowered, {len(gaps)} gaps, {len(e4)} differences")
        errors += e4
    if a.gaps:
        e3, orders = check_gaps(json.loads(a.gaps.read_text(encoding="utf-8")), lines)
        errors += e3
        for o in orders:
            print(o)
    for e in errors:
        print("ERROR:", e)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())

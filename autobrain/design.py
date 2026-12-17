"""Design a brain from a body card: senses, actions, needs and a few numbers -> wants sheet -> capability plan.

Research prototype (thread "Design brains automatically from senses and actions", 2026-12-13). It writes the
ladder's own formats (volumes/PLAN_ir.md: layer 2 wants sheet, layer 3 capability plan) by named rules only,
each tied to a lesson in LESSONS.md, and checks the result with the tools the compiler and IR threads own:

    python autobrain/design.py autobrain/bodies/fish.body.json          # sheet + plans + trace + comparison
    python autobrain/design.py autobrain/bodies/fish.body.json --clash  # also lower and rerun every clash

It changes nothing in volumes/: it only reads the shelf (volumes.door, volumes.shelves), the ladder checker
(volumes.ladder), the lowering template (volumes.lower.lower_twowant) and the clash runner (volumes.clash).

Every decision is appended to a trace: (rule, lesson, what it decided, evidence kind). The evidence kind says
whether the rule rests on a measurement in this repository ("measured") or is carried over to a case the
measurement did not cover ("inferred").

Port and want names follow the hand sheet's convention (s, v, c, y, <x>_k, carry_<meaning>) because the
compiler's fish template and the clash runner read those names. Names are not design: the comparison checks
functions and wiring.
"""
import argparse
import json
import math
import re
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from volumes import door as D, shelves as S, ladder as L   # noqa: E402

OUT = ROOT/"autobrain"/"out"
ASSEMBLIES = ROOT/"volumes"/"assemblies"
RANGES = json.loads((ROOT/"volumes"/"school_ranges.json").read_text(encoding="utf-8"))["families"]


# Functions the bug needs that the ladder's vocabulary (volumes/ladder.py FUNCTIONS, IR thread) lacks: added here
# only, in this process, and reported as an ask. "turn" is the half-turn mirror op (geometry, L06).
EXTRA_FUNCTIONS = {"step": dict(jobs=("leg",), ops=("turn",))}


class Trace(list):
    def add(self, rule, lesson, did, kind):
        self.append(dict(rule=rule, lesson=lesson, did=did, evidence=kind))


# ---------------------------------------------------------------- layer 2: body card -> wants sheet

def port(role, code, rng, sign, tick, size=None):
    p = dict(role=role, code=code, range=list(rng), sign=sign, tick_ms=tick)
    if size:
        p["size"] = size
    return p


# The volume's own memory window, in ticks: measured on the chorus volume, the same for every input
# rate (chorus-levels/README.md, 3 seeds). A need that must outlive it needs slower tissue, not a
# slower input, so the designer grows a holding line instead of leaving it to the state.
WINDOW_TICKS = 8


def vernier_pitches(ticks):
    """The smallest pair of coprime ring pitches whose re-entry can be `ticks` long (vernier/grow.py)."""
    from vernier.grow import pitches
    return pitches(ticks)


def ramp(n, step=0.05):
    return [round(step*(k + 1), 4) for k in range(n)]


def derive_sheet(card, T, rules="general"):
    """Want lines from the card's needs, senses, actions and body, by rules G1-G5; clash rows by templates C*."""
    tick, N, nums = card["tick_ms"], card["body"]["segments"], card["numbers"]
    beat = nums["beat_ticks"]
    root = dict(id=card["name"], ports={}, scopes=[])
    head = dict(id="head", ports={}, wants=[])
    body = dict(id="body", wants=[])
    cord = dict(id="cord", wants=[])
    joint = dict(id="joint", wants=[])
    for name, s in card["senses"].items():
        root["ports"][name] = port("sense", s["code"], s["range"], s["sign"], tick, s.get("size"))
    for name, a in card["actions"].items():
        root["ports"][name] = port("act", a["code"], a["range"], a["sign"], tick, a.get("size"))
    act = next(iter(card["actions"]))           # the one action ring (joint angles along the chain)
    head_made = []                               # (port, meaning, range, signed) of wants the head makes for the joints

    general = rules == "general"
    leg_act = next((a for a, x in card["actions"].items() if x.get("at") == "legs"), None)
    own = next((n for n, x in card["senses"].items() if x.get("proprio")), None)
    for need in card["needs"]:
        sense = card["senses"][need["sensed_by"]]
        eye = need["sensed_by"]
        # G1b (added 12-13 for the bug, out of sample): a mirror pair of senses already says the side -> turn toward
        if general and need.get("approach") and sense["code"] == "pair" and "mirror" in sense.get("layout", ""):
            root["ports"]["s"] = port("internal", "dip", [-nums["steer_max"], nums["steer_max"]],
                                      "steer: + = turn left, toward the brighter left eye", tick)
            head["wants"].append(dict(
                id="turn", does="turn_toward", senses=[eye], acts=["s"],
                clash=dict(situations=[{eye: [1.0, 0.0], "tick": 0}, {eye: [0.0, 1.0], "tick": 0}],
                           expect=[dict(port="s", tick=2, case=0, interval=[0.05, nums["steer_max"]], reads="sign"),
                                   dict(port="s", tick=2, case=1, interval=[-nums["steer_max"], -0.05], reads="sign")],
                           rules_out=f"turning away from the {need['what']}, or toward the dimmer eye"),
                paraphrases=dict(keep=f"Turn toward the eye that sees more {need['what']}.",
                                 change=f"Turn toward the eye that sees less {need['what']}.")))
            head_made.append(("s", "steer", nums["steer_max"], True))
            T.add("G1b approach (pair)", "L37 (mirror sides), shelf job seek", f"need {need['what']} + mirror pair {eye} -> turn_toward ({eye}->s)",
                  "measured on the bug (seek parts); added after stage 1 missed it")
        # G1: approach + a directional ring that reports the needed thing -> locate (side) then turn toward it
        if need.get("approach") and sense["code"] == "ring" and "direction" in sense.get("layout", ""):
            n = sense["size"]
            head["ports"]["bearing"] = port("internal", "dip", [-1, 1],
                                            f"where the {need['what']} is: + = right of ahead, - = left", tick)
            right = [0.0]*n
            right[3 % n] = 1.0                    # one blob 3 directions right of ahead
            left = [0.0]*n
            left[(-3) % n] = 1.0                  # C1: the body's left-right mirror gives the clash pair (L37, L06)
            head["wants"].append(dict(
                id="locate", does="locate", senses=[eye], acts=["bearing"],
                clash=dict(situations=[{eye: right, "tick": 0}, {eye: left, "tick": 0}],
                           expect=[dict(port="bearing", tick=1, case=0, interval=[0.05, 1], reads="sign"),
                                   dict(port="bearing", tick=1, case=1, interval=[-1, -0.05], reads="sign")],
                           rules_out=f"a reading that reports {need['what']} without its side (mirror cases alike)"),
                paraphrases=dict(keep=f"Notice on which side the {need['what']} lies.",
                                 change=f"Notice how much {need['what']} there is.")))
            root["ports"]["s"] = port("internal", "dip", [-nums["steer_max"], nums["steer_max"]],
                                      "steer: which way the head should turn, same sign as bearing", tick)
            head["wants"].append(dict(
                id="turn", does="turn_toward", senses=["bearing"], acts=["s"],
                clash=dict(situations=[{"bearing": 0.5, "tick": 0}, {"bearing": -0.5, "tick": 0}],
                           expect=[dict(port="s", tick=2, case=0, interval=[0.05, nums["steer_max"]], reads="sign"),
                                   dict(port="s", tick=2, case=1, interval=[-nums["steer_max"], -0.05], reads="sign")],
                           rules_out=f"turning away from the {need['what']} (sign swapped)"),
                paraphrases=dict(keep=f"Head for the {need['what']}.", change=f"Keep clear of the {need['what']}.")))
            head_made.append(("s", "steer", nums["steer_max"], True))
            T.add("G1 approach", "shelf jobs bearing, steer (L48: oracle first)",
                  f"need {need['what']} + directional ring {eye} -> locate ({eye}->bearing), turn_toward (bearing->s)",
                  "measured on the fish, bug and fly; inferred for other bodies")
        # G2: arousal while sensed -> a want level (the owner's 'emotional reaction': senses, needs, wants)
        if need.get("arousal") == "while sensed":
            vg = nums["vigour"]
            root["ports"]["v"] = port("internal", "dip", [0, vg["max"]],
                                      f"vigour: wave amplitude multiplier, {vg['full']} = full, {vg['cruise']} = cruise", tick)
            seen = [0.0]*sense["size"]
            seen[5] = nums["food_seen_level"]
            head["wants"].append(dict(
                id="vigour", does="want_level", senses=[eye], acts=["v"],
                clash=dict(situations=[{eye: seen, "tick": 0}, {eye: [0.0]*sense["size"], "tick": 0}],
                           expect=[dict(port="v", tick=0, case=0, interval=[vg["full"] - .1, vg["full"] + .1], reads="magnitude"),
                                   dict(port="v", tick=0, case=1, interval=[vg["cruise"] - .1, vg["cruise"] + .1], reads="magnitude")],
                           rules_out="constant vigour"),
                paraphrases=dict(keep=f"Swim hard while {need['what']} is in view, otherwise cruise.",
                                 change=f"Swim hard when no {need['what']} is in view.")))
            head_made.append(("v", "vigour", vg["max"], False))
            T.add("G2 arousal", "CLAUDE.md: start creature schools from an emotional reaction",
                  f"need {need['what']} with arousal while sensed -> want_level ({eye}->v)",
                  "given by the card (the card names the reaction; no rule invents it)")

        # G6 (12-17): evidence that must outlive the volume's own window -> a holding line on slow tissue.
        # The window is about 8 ticks whatever the input's rate: capacity in a stream's own steps halves
        # when its rate halves, and a pulsed level 8 ticks apart keeps 0.42 of 20, one 16 apart 0.01
        # (chorus-levels/README.md, 3 seeds). Longer than that cannot be left to the state.
        patience = need.get("patience_ticks")
        if patience and patience > WINDOW_TICKS:
            # The card says how long, never how slow: two coprime ring pitches whose re-entry IS that
            # many ticks (vernier/grow.py, L142), so the holding time is derived and can be said back.
            # The owner, 12-17 01:04: use seams to modulate it. A ring that re-enters is the seam
            # placement, not a decay number, and the same object latches when it is plastic (dents).
            rings = vernier_pitches(patience)
            root["ports"]["m"] = port("internal", "dip", [0, 1],
                                      f"held evidence of {need['what']}: 1 just after it was sensed, "
                                      f"fading over {patience} ticks", tick)
            once = [0.0]*(sense.get("size") or 1)
            once[len(once)//2] = nums.get("food_seen_level", 1.0)
            head["wants"].append(dict(
                id="hold", does="hold", senses=[eye], acts=["m"],
                params=dict(patience_ticks=patience, window_ticks=WINDOW_TICKS,
                            pitches=list(rings), entries=[patience % rings[0], patience % rings[1]],
                            cells=sum(rings)),
                clash=dict(situations=[{eye: once, "tick": 0}],
                           expect=[dict(port="m", tick=max(1, patience - 1), case=0,
                                        interval=[0.3, 1.0], reads="magnitude"),
                                   dict(port="m", tick=3*patience, case=0,
                                        interval=[0.0, 0.2], reads="magnitude")],
                           rules_out=f"a state that forgets inside the volume's own {WINDOW_TICKS}-tick window, "
                                     f"and rings whose re-entry is not {patience} ticks"),
                paraphrases=dict(keep=f"Keep knowing about {need['what']} for {patience} ticks after it is gone.",
                                 change=f"Forget {need['what']} as soon as it is out of sight.")))
            T.add("G6 patience", "L233 (a volume's memory is a duration, not a count); L142 (a beat is two "
                  "ring sizes and a re-entry)",
                  f"need {need['what']} with patience_ticks {patience} > {WINDOW_TICKS} -> hold ({eye}->m) "
                  f"on rings {rings[0]} and {rings[1]}, {sum(rings)} cells",
                  "measured on the chorus volume (chorus-levels/README.md); no creature has worn it yet")

    # G3: locomotion by undulation over N joints -> a clock and a travelling wave, one slice per joint
    if card["body"]["locomotion"] == "undulate" or (general and card["body"]["locomotion"] == "walk"):
        root["ports"]["c"] = port("internal", "arrow", [-1, 1], f"body clock phase arrow, period {beat} ticks", tick)
        root["ports"]["y"] = port("internal", "ring", [-1, 1], "clock copy at each joint, delayed one tick per joint",
                                  tick, N)
        lo = math.ceil(2.5*beat)
        body["wants"].append(dict(
            id="clock", does="oscillate", senses=[], acts=["c"], params=dict(period_ticks=beat),
            clash=dict(situations=[{"note": "no inputs; the ring's start-up kick is the host's", "tick": 0}],
                       expect=[dict(port="c", flip=[lo, lo + beat//2])],
                       rules_out="a clock that settles or runs at another period: x of c changes sign across half a period"),
            paraphrases=dict(keep="Keep a steady beat for the swimming wave.", change="Beat only when food is seen.")))
        body["wants"].append(dict(
            id="wave", does="travel_wave", senses=["c"], acts=["y"],
            clash=dict(situations=[{"c": [0.5, 0], "tick": 0}, {"c": [-0.5, 0], "tick": 0}],
                       expect=[dict(port="y", tick=beat, differ=[0, 1], min_gap=0.05),
                               dict(port="y", element=N - 1, arrive=[0, beat - 1], level=0.3, case=0)],
                       rules_out="a chain that loses the beat or its sign before the tail, or delivers it later than one beat"),
            paraphrases=dict(keep="Pass the beat from head to tail, one joint per tick.",
                             change="Pass the beat from tail to head.")))
        T.add("G3 rhythm", "L102 (a travelling wave turns how long ago into how far away); L07 (school a chain as a chain)",
              f"undulation over {N} joints -> oscillate (period {beat}) + travel_wave c->y, one slice per joint",
              "measured: fish, millipede, bug bodies")

    # G4: a want made at the head and read at every joint -> one carry line per want (a nerve), over N slices
    for p, meaning, top, signed in head_made:
        root["ports"][f"{p}_k"] = port("internal", "ring", [-top if signed else 0, top],
                                       f"{meaning} as each joint hears it", tick, N)
    for p, meaning, top, signed in head_made:
        others = [q for q in head_made if q[0] != p]
        a = 0.4 if signed else 1.0                      # a value inside the want's working range
        sits = [{p: a, "tick": 0, **{q[0]: (0.4 if not q[3] else 0) for q in others}}]
        rows = [dict(port=f"{p}_k", tick=40, case=0, interval=[round(.75*a, 3), round(1.25*a, 3)], reads="magnitude")]
        if signed:
            sits.append({p: -a, "tick": 0, **{q[0]: (0.4 if not q[3] else 0) for q in others}})
            rows.append(dict(port=f"{p}_k", tick=40, case=1, interval=[-round(1.25*a, 3), -round(.75*a, 3)], reads="magnitude"))
        sits.append({p: 0, "tick": 0, **{q[0]: 0.4 for q in others}})          # C4: cross row, the other want on (L60)
        rows.append(dict(port=f"{p}_k", tick=40, case=len(sits) - 1, interval=[-0.1, 0.1], reads="magnitude"))
        lvl = round(a/2, 2)
        rows += [dict(port=f"{p}_k", element=0, arrive=[0, beat//2], level=lvl, case=0),       # L100: deadlines
                 dict(port=f"{p}_k", element=N - 1, arrive=[0, beat - 1], level=lvl, case=0)]
        cord["wants"].append(dict(
            id=f"carry_{meaning}", does="relay", senses=[p], acts=[f"{p}_k"], params=dict(joints=N),
            clash=dict(situations=sits, expect=rows,
                       rules_out=f"a joint that loses, flips or scales the {meaning}, hears another want as {meaning}, "
                                 "or hears it later than half a beat (head) or one beat (tail)"),
            paraphrases=dict(keep=f"Every joint learns the head's {meaning}.",
                             change=f"Every joint learns something other than the {meaning}.")))
    T.add("G4 carry", "L100 (deadlines, not windows); L60 (cross rows); L97 decides sharing later, in the plan",
          f"{len(head_made)} head-made wants read at {N} joints -> {len(head_made)} relay lines; sharing is a plan pass, not a want",
          "measured on the fish (PRs 296, 303); inferred elsewhere")

    if card["body"]["locomotion"] == "walk" and general and leg_act:
        # G5b (added for the bug): each leg steps from the wave and steer of its segment and its own state; right legs mirrored
        senses = ["y"] + [f"{p}_k" for p, *_ in head_made] + ([own] if own else [])
        joint["id"] = "leg"
        joint["wants"].append(dict(
            id="step", does="step", senses=senses, acts=[leg_act],
            clash=dict(situations=[{"y": 0.5, "tick": 0}, {"y": -0.5, "tick": 0}],
                       expect=[dict(port=leg_act, tick=2, differ=[0, 1], min_gap=0.05)],
                       rules_out="a leg that ignores the wave (template: a second reader must add the stance/swing rows)"),
            paraphrases=dict(keep="Swing each leg with the beat of its segment, leaning with the steer.",
                             change="Swing every leg at once, whatever the beat.")))
        T.add("G5b step", "L06 (sign changes by geometry: right legs through a half turn); L07 (school a chain as a chain)",
              f"walk on {card['body']['segments']} x {card['body'].get('legs_per_segment', 2)} legs -> one step line per leg "
              f"({', '.join(senses)} -> {leg_act}), right side mirrored", "measured on the bug; added after stage 1 missed it")
        T.add("G6 twist?", "L98 (a twist multiplies)", "no rule asks for a steer-dependent stride gain: the twist the hand bug "
              "carries came from the arena's search (stage DT), not from the body; not added", "a design the rules cannot derive")
        root["scopes"] = [head, body, cord, joint]
        return dict(format="wants-sheet", version=1, sentence=card["sentence"], written_by="autobrain (claude:e7zbqv)",
                    judged_by="pending: generated from a body card; clashes are templates, a second reader has not judged them",
                    source=f"autobrain/design.py from {card['name']}.body.json", scope=root)
    # G5: the action ring mixes the joint's wave, vigour and steer (per-joint scope)
    amp, gs = nums["wave_amp"], nums["steer_gain"]
    f = lambda s, v, y: round(amp*v*y - gs*s, 6)   # noqa: E731
    sits = [dict(s_k=0, v_k=1, y=0.5, tick=0), dict(s_k=0, v_k=0.4, y=0.5, tick=0), dict(s_k=1, v_k=0, y=0.5, tick=0),
            dict(s_k=0, v_k=1, y=ramp(N), tick=0, note="a different value on every joint (L71, L56)"),
            dict(s_k=0, v_k=ramp(N), y=0.5, tick=0, note="vigour differs per joint"),
            dict(s_k=ramp(N), v_k=0, y=0.5, tick=0, note="steer differs per joint")]
    rows = []
    for c, st in enumerate(sits):
        vals = [f(*(st[k][j] if isinstance(st[k], list) else st[k] for k in ("s_k", "v_k", "y"))) for j in range(N)]
        tol = lambda x: max(0.01, abs(x)*0.05) if c < 3 else max(0.003, abs(x)*0.05)  # noqa: E731
        iv = [[round(x - tol(x), 4), round(x + tol(x), 4)] for x in vals]
        rows.append(dict(port=act, tick=0, case=c, interval=iv[0] if c < 3 else iv, reads="magnitude"))
    joint["wants"].append(dict(
        id="bend", does="mix", senses=["s_k", "v_k", "y"], acts=[act], params=dict(AMP=amp, GS=gs),
        clash=dict(situations=sits, expect=rows,
                   rules_out="vigour that does not scale the wave, steer leaning the wrong way, or a joint that reads "
                             "another joint's wave, vigour or steer"),
        paraphrases=dict(keep="Swim with the beat, harder with more vigour, and lean toward the steer.",
                         change="Lean toward the steer only.")))
    T.add("G5 mix", "L98 (a product needs a second ripple); L71 (distinct values per ring element)",
          f"action ring {act}: wave x vigour, minus steer, per joint", "measured on the fish; the formula is the card's")
    root["scopes"] = [head, body, cord, joint]
    return dict(format="wants-sheet", version=1, sentence=card["sentence"], written_by="autobrain (claude:e7zbqv)",
                judged_by="pending: generated from a body card; clashes are templates, a second reader has not judged them",
                source=f"autobrain/design.py from {card['name']}.body.json", scope=root)


# ---------------------------------------------------------------- layer 3: wants sheet -> capability plan

def shelf_rows():
    return {r["id"]: r for r in D.report(everything=True)}


def meta(pid):
    return json.loads((S.PARTS/(pid + ".json")).read_bytes())


def assembly_for(pid, kind, n):
    for f in sorted(ASSEMBLIES.glob("*.json")):
        a = json.loads(f.read_bytes())
        if kind == "chain" and a.get("kind") == "chain" and a.get("pieces") == [[pid, n]]:
            return f.stem
        if kind == "ring" and a.get("kind") == "ring" and a.get("part") == pid and a.get("n") == n:
            return f.stem
    return None


CODES = ("arrow", "ring", "eye", "dip")
PORTS_LABEL = "text"
PORTS = None   # part id -> {in, out, steer_sign} from a translation (--ports); None = the text parser below


def code_of(text):
    """Stand-in: the first port code word in a part's free-text port field (stage 4 of PLAN_ir.md would declare it)."""
    words = re.findall(r"[a-z]+", str(text).lower())
    w = next((w for w in words if w in CODES), None)
    return {"eye": "pair"}.get(w, w)


def load_ports(spec):
    """--ports text | key | <answers.json>[:A|B]. key = the hand key (autobrain/translate/key.json, first answer of
    each field); a model's answers file maps each port description to codes for every part sharing it. Descriptions
    a few-shot run used as examples take the key's answer (the model was shown exactly that)."""
    if spec == "text":
        return None
    sys.path.insert(0, str(ROOT/"autobrain/translate"))
    import translate as TR
    key = json.loads((ROOT/"autobrain/translate/key.json").read_text(encoding="utf-8"))["parts"]
    T = TR.templates()
    by_t = {n: {f: v[0] for f, v in key[next(k for k in key if k in t["parts"])].items()} for n, t in T.items()}
    if spec != "key":
        path, _, pid = spec.partition(":")
        res = json.loads(Path(path).read_text(encoding="utf-8"))
        for n, a in res["answers"].items():
            if a.get(pid or "A"):
                by_t[n] = {f: a[pid or "A"].get(f) for f in ("in", "out", "steer_sign")}
    return {part: by_t[n] for n, t in T.items() for part in t["parts"]}


def reads(pid):
    if PORTS is not None:
        return PORTS.get(pid, {}).get("in")
    port = meta(pid).get("port") or {}
    return code_of((port.get("fields") or [port.get("reads", "")])[0])


def writes(pid):
    if PORTS is not None:
        return PORTS.get(pid, {}).get("out")
    port = meta(pid).get("port") or {}
    return code_of((port.get("outputs") or [port.get("writes", "")])[0])


def steer_sign(pid):
    return (PORTS or {}).get(pid, {}).get("steer_sign")


def fits(a, b):
    """two port codes can be joined: equal, or either unknown / several fields (multi says nothing about each)"""
    return not a or not b or "multi" in (a, b) or a == b


def wanted_sign(sheet, name, depth=3):
    """which way + turns on the sheet's steer port: '+ = turn left' / '+ = right', following 'same sign as <port>'"""
    p = port_of(sheet, name) or {}
    txt = str(p.get("sign", ""))
    m = re.search(r"\+ = (?:turn )?(left|right)", txt)
    if m:
        return m.group(1)
    m = re.search(r"same sign as (\w+)", txt)
    return wanted_sign(sheet, m.group(1), depth - 1) if m and depth else None


def rank(rows, jobs, layout, lowerable, upstream=None, sense_code=None, sign=None):
    """Shelf candidates for a job, best first, by the door's own conditions (volumes/door.py) then density.
    With `upstream` (the part that writes this line's input) a candidate must read the code that part writes; with
    `sense_code` (the line reads a body sense) it must read that code; with `sign` its steer must turn that way."""
    out = []
    want_in = writes(upstream) if upstream else sense_code
    for r in rows.values():
        if r["job"] not in jobs or "no_hand" in r["missing"] or "port" in r["missing"]:
            continue                                             # a part fed by a hand scaffold cannot serve alone
        if want_in and not fits(want_in, reads(r["id"])):
            continue
        if sign and steer_sign(r["id"]) in ("left", "right") and steer_sign(r["id"]) != sign:
            continue
        _, passed = D.density_record(meta(r["id"]))
        asm = assembly_for(r["id"], *layout) if layout else None
        runs = bool(asm) if layout else "compiles" not in r["missing"]
        key = (not runs if lowerable else 0, r["status"] != "ready", "links" in r["missing"],
               -len(passed or []), len(r["missing"]), r["id"])
        out.append((key, r["id"], asm, passed, r))
    return sorted(out)


def derive_plan(sheet, card, T, lowerable, port_match=True):
    rows = shelf_rows()
    writer = {}                                              # port -> part id that writes it
    lines, _ = {}, None
    errs, lines = L.check_sheet(sheet)
    N, beat = card["body"]["segments"], card["numbers"]["beat_ticks"]
    plan, orders, alts, questions = [], [], [], []
    mode = "lowerable today" if lowerable else "best on the shelf"
    for want, ln in lines.items():
        does = ln["does"]
        jobs = L.FUNCTIONS[does]["jobs"]
        layout = {"oscillate": ("ring", beat//2 - 1), "travel_wave": ("chain", N), "relay": ("chain", N)}.get(does)
        if does == "oscillate":
            T.add("P1 ring length", "assemblies ring7 (period 16) and libbug_clock_B (7 slices, period 16)",
                  f"{want}: an inverting ring of n slices + 1 field beats with period 2(n+1) -> n = {beat//2 - 1}",
                  "measured on two rings")
        if does == "step" and card["body"].get("mirror") == "left-right":
            cands = rank(rows, jobs, None, lowerable)
            by = [dict(kind="op", made_of="geometry", op="turn", params=dict(angle="half", where="right legs' (wave, steer)"))]
            if cands:
                key, pid, asm, passed, r = cands[0]
                by.append(dict(kind="part", id=pid, density=1))
                T.add("P2 door", "door conditions", f"{want}: {pid} ({r['status']}, misses {r['missing'] or 'nothing'}) of {len(cands)}", "measured (door report)")
            T.add("P10 mirror", "L06", f"{want}: right legs hear (wave, steer) through a half turn: geometry, no second part", "measured on the bug")
            plan.append(dict(want=want, by=by))
            continue
        if does in ("mix",):
            by = [dict(kind="op", made_of="hand rule", op="gain", retire="a trained mixer cell per joint"),
                  dict(kind="op", made_of="hand rule", op="product",
                       retire="a multiplying part with a second-ripple read-out (L98), schooled on |v|<=1.5, |y|<=1"),
                  dict(kind="op", made_of="hand rule", op="add", retire="a field adder (fsum) fed in its schooled range (L03)")]
            T.add("P5 product", "L98", f"{want}: a*b by an arrow-port-only part fails by symmetry (1.00 miss, 3 seeds); "
                  "no shelf mult part is ready -> product stays a named hand op with its retirement", "measured")
            plan.append(dict(want=want, by=by))
            continue
        up = next((writer[p] for p in ln.get("senses", []) if p in writer), None) if port_match else None
        body = [p for p in ln.get("senses", []) if p not in writer]
        bp = (port_of(sheet, body[0]) or {}) if port_match and PORTS is not None and not up and len(body) == 1 else {}
        sense = bp.get("code") if bp.get("role") == "sense" else None    # a body sense, not a hand op's output
        sign = wanted_sign(sheet, ln["acts"][0]) if port_match and PORTS is not None and does == "turn_toward" else None
        cands = rank(rows, jobs, layout, lowerable, up, sense, sign)
        source = "stand-in: parsed from free text" if PORTS is None else f"port codes from {PORTS_LABEL}"
        if up and writes(up):
            T.add("P2b port match", "L05 (parts are schooled on one upstream); PLAN_ir stage 4 (codes on ports)",
                  f"{want}: reads what {up} writes ({writes(up)}): {len(cands)} candidates left", source)
        elif sense:
            T.add("P2b port match", "L05; PLAN_ir stage 4 (codes on ports)",
                  f"{want}: reads the body sense {body[0]} ({sense}): {len(cands)} candidates left", source)
        if sign:
            T.add("P2c steer sign", "L110 (ports need machine-read code, sign and range)",
                  f"{want}: + must turn {sign}; parts whose steer turns the other way dropped", source)
        if not cands:
            op = {"want_level": "threshold"}.get(does)
            by = [dict(kind="op", made_of="hand rule", op=op,
                       retire="a trained want-level cell meets the line's clash at 1/2x-3x, 3 seeds")] if op else \
                 [dict(kind="gap", order=f"school a {does} part: port {ln['senses']}->{ln['acts']}, density 1/2x-3x")]
            T.add("P2 door", "door conditions (port, links, density, made_of, no_hand, compiles)",
                  f"{want}: no shelf part for {jobs} without a hand scaffold input -> {by[0].get('op') or 'gap'}",
                  "measured (door report)")
            plan.append(dict(want=want, by=by))
            continue
        key, pid, asm, passed, r = cands[0]
        for p in ln["acts"]:
            writer[p] = pid
        entry = dict(kind="part", id=pid, density=1)
        if layout and layout[0] == "ring":
            entry["params"] = dict(ring_slices=layout[1])
        if layout and layout[0] == "chain" and does == "relay":
            entry["params"] = dict(chain_slices=layout[1])
        by = [entry]
        if layout and not asm:
            orders.append(f"compiler: export a {layout[0]} of {layout[1]} x {pid} (volumes/assemblies) so {want} can lower")
        T.add("P2 door", "door conditions, then density passed (L24, L25, L44)",
              f"{want}: {pid} ({r['status']}, misses {r['missing'] or 'nothing'}, density passed {passed}) "
              f"of {len(cands)} candidates [{mode}]", "measured (door report)")
        if does == "relay":                                  # P3: range adapters (L03, L61)
            pname = ln["senses"][0]
            top = max(abs(x) for x in port_of(sheet, pname)["range"])
            fam = RANGES.get(S_family(pid))
            if fam and top > fam["max"]:
                k = Fraction(1, math.ceil(top/fam["max"]))
                by = [dict(kind="op", made_of="hand rule", op="gain", params=dict(k=str(k)), where="in",
                           retire="a relay schooled on the want's full range"), entry,
                      dict(kind="op", made_of="hand rule", op="gain", params=dict(k=str(1/k)), where="out",
                           retire="a relay schooled on the want's full range")]
                T.add("P3 range", "L03, L61",
                      f"{want}: port {pname} reaches {top}, {pid} was schooled on |x| <= {fam['max']} "
                      f"(family {S_family(pid)}) -> gain {k} in, {1/k} out", "measured (two cords: v 1.0 -> .70 without)")
        plan.append(dict(want=want, by=by))

    # P4: share a cord? (L97 hormones vs nerves; owner: as few hand-written parts as possible)
    relays = [w for w, ln in lines.items() if ln["does"] == "relay"]
    window = beat                                            # a perpendicular carrier needs >= 16 ticks (L97)
    slow = [w for w in relays if beat - 1 >= window - 1]     # deadline: tail within one beat (L100)
    decoder_is_part = False                                  # today the demodulator is hand ops (lower.py)
    share = len(slow) >= 2 and decoder_is_part
    T.add("P4 share", "L97 (merge only slow wants, few readers, beside a clock); owner rule: fewest hand-written parts",
          f"{len(relays)} relay lines, {len(slow)} slow enough (deadline one beat = window, at the edge), "
          f"{N} readers, decoder is {'a part' if decoder_is_part else 'hand ops (4 per reader)'} -> "
          f"{'share one cord' if share else 'one cord per want; the shared cord kept as an alternative'}",
          "measured: capacity 8 wants at 1x-3x (PR 296); inferred: the reader count limit")
    if not share and len(slow) >= 2:
        alts.append(dict(id="shared_cord", differs="one wave-relay cord shared through a share_channel pass",
                         costs=f"saves one {N}-slice cord; adds a decoder (delay, product, mean, divide) per joint as hand ops",
                         diverges_on="nothing in the clashes if both pass: the choice is cost, which the owner set as an "
                                     "experimental condition", plan="volumes/ladder/twowant2.plan.json"))
        questions.append("Steer's deadline (one beat) equals the shared cord's window: is the fish's steer slow enough "
                         "to share, or should a faster carrier be schooled first?")

    # P6: choose? (L50, L72)
    actions = [w for w, ln in lines.items() if ln["does"] in ("choose",)]
    T.add("P6 choose", "L50 (a chooser pays only when cases need incompatible actions); L72 (ring-wide mean)",
          f"{len(card['needs'])} need(s), no two needs pull the action ring apart -> no chooser line"
          if not actions else "chooser with a ring-wide mean on even points", "measured (L50 in two bodies)")
    # P7: efference copy? (L101, L54, L80)
    for name, s in card["senses"].items():
        if s.get("moves_with") == "head" and card["body"]["locomotion"] == "undulate":
            T.add("P7 efference", "L80 (oracle first); L101 (a copy must under-predict); L54 (own turn vs source)",
                  f"{name} turns with the head, which the bends swing: reafference. Not added: first run the board with "
                  "the true food bearing (oracle) vs the eye; add a copy only if the gap is large, sized <= 0.8 of "
                  "the measured reafference", "inferred: measured in the fly, not in the fish")
    # P8: lag budget (L08, L100)
    lag = 1 + 1 + N                                          # locate + turn + one tick per relay slice
    T.add("P8 lag", "L08 (a tick per join), L100 (deadline)",
          f"eye -> tail bend about {lag} ticks; the cord alone {N} ticks vs the deadline {beat - 1}: fits",
          "predicted here; compared with the clash run below")
    # P9: evaluation order for the hand-rule and gap lines (L80, L09)
    for row in plan:
        if any(b["kind"] in ("op", "gap") and b.get("made_of") != "geometry" for b in row["by"]):
            T.add("P9 oracle first", "L80, L09", f"{row['want']}: before schooling its replacement, run the board with "
                  "the exact rule in place and with it removed; school only if the removal costs the body", "procedure")
    return dict(format="capability-plan", version=1, sheet_sha256=L.sha(sheet), lines=plan, alternatives=alts,
                open_questions=questions, answered=[],
                made_by=f"autobrain/design.py ({mode}) from {card['name']}.body.json"), orders


def port_of(sheet, name):
    def walk(sc):
        if name in sc.get("ports", {}):
            return sc["ports"][name]
        for c in sc.get("scopes", []):
            p = walk(c)
            if p:
                return p
    return walk(sheet["scope"])


def S_family(pid):
    from volumes import ranges
    return ranges.family(meta(pid))


# ---------------------------------------------------------------- comparison with the hand designs

def wiring(sheet):
    _, lines = L.check_sheet(sheet)
    return {w: (ln["does"], tuple(ln.get("senses", [])), tuple(ln["acts"])) for w, ln in lines.items()}


def compare_sheets(gen, hand):
    g, h = wiring(gen), wiring(hand)
    rows = []
    for w in sorted(set(g) | set(h)):
        rows.append(dict(want=w, generated=g.get(w), hand=h.get(w), same=g.get(w) == h.get(w)))
    gp, hp = {}, {}
    for d, sh in ((gp, gen), (hp, hand)):
        def walk(sc, path):
            for k, p in sc.get("ports", {}).items():
                d[k] = (p["role"], p["code"], p.get("size"), tuple(p["range"]))
            for c in sc.get("scopes", []):
                walk(c, path)
        walk(sh["scope"], "")
    ports = [dict(port=k, generated=gp.get(k), hand=hp.get(k), same=gp.get(k) == hp.get(k)) for k in sorted(set(gp) | set(hp))]
    return dict(wants=rows, ports=ports)


def view(by):
    if by["kind"] == "part":
        return f"part {by['id']}" + (f" {by['params']}" if by.get("params") else "")
    if by["kind"] == "op":
        return f"op {by['op']}" + (f" {by['where']} {by['params']['k']}" if by.get("where") else "")
    return by["kind"] + (" " + by.get("id", "") if by.get("id") else "")


def compare_plans(gen, hand):
    g = {r["want"]: [view(b) for b in r["by"]] for r in gen["lines"]}
    h = {r["want"]: [view(b) for b in r["by"]] for r in hand["lines"]}
    return [dict(want=w, generated=g.get(w), hand=h.get(w), same=g.get(w) == h.get(w)) for w in sorted(set(g) | set(h))]


# ---------------------------------------------------------------- run

def clash_run(sheet, plan, mutants):
    from volumes.lower import lower_twowant
    from volumes import clash
    board, gaps = lower_twowant(sheet, plan)
    res = clash.clashes(sheet, board)
    out = dict(gaps=[g["want"] for g in gaps], clashes=[dict(want=r["want"], status=r["status"]) for r in res],
               worst={r["want"]: r.get("worst") for r in res if r["status"] != "not runnable"})
    if mutants:
        rep = clash.mutation_report(sheet, board)
        out["mutants"] = rep if isinstance(rep, (dict, list)) else str(rep)
    return out, board


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument("card", type=Path)
    cli.add_argument("--hand-sheet", type=Path, default=ROOT/"volumes/ladder/twowant2.sheet.json")
    cli.add_argument("--hand-plans", type=Path, nargs="*", default=[ROOT/"volumes/ladder/twowant2_two_cords.plan.json",
                                                                       ROOT/"volumes/ladder/twowant2.plan.json"])
    cli.add_argument("--clash", action="store_true", help="lower the lowerable plan and rerun every clash")
    cli.add_argument("--no-port-match", action="store_true", help="ablation: rank parts by the door alone")
    cli.add_argument("--mutants", action="store_true", help="also count the standard wrong builds each sheet kills")
    cli.add_argument("--ports", default="text",
                     help="where port codes come from: text (parser), key (hand key), or <answers.json>[:A|B] (a model)")
    cli.add_argument("--tag", default="", help="suffix for output files (keeps runs with other --ports apart)")
    cli.add_argument("--rules", choices=("general", "fish"), default="general",
                     help="fish = the rule set merged in PR 321, before the bug (stage 1 of the out-of-sample test)")
    a = cli.parse_args(argv)
    global PORTS, PORTS_LABEL
    PORTS, PORTS_LABEL = load_ports(a.ports), a.ports
    card = json.loads(a.card.read_text(encoding="utf-8"))
    OUT.mkdir(parents=True, exist_ok=True)
    T = Trace()
    try:
        sheet = derive_sheet(card, T, a.rules)
    except KeyError as err:
        print(f"designer stopped: the card lacks {err} (a fish-only rule ran on this body)")
        return 1
    if a.rules == "general" and len(card["body"].get("gaits", [])) > 1:    # gaits, arrow senses, costs (gaits.py)
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import gaits
        EXTRA_FUNCTIONS.update(gaits.FUNCTIONS)
        numbers = gaits.extend(card, sheet, T)
        (OUT/f"{card['name']}{a.tag}.design.json").write_text(json.dumps(numbers, indent=1) + "\n", encoding="utf-8")
    if card["name"] != "fish":
        return other_body(a, card, sheet, T)
    e, lines = L.check_sheet(sheet)
    print(f"generated sheet: {len(lines)} want lines, ladder check errors {len(e)}", *e, sep="\n  ")
    hand = json.loads(a.hand_sheet.read_text(encoding="utf-8"))
    report = dict(card=a.card.name, sheet_check=e, sheet_vs_hand=compare_sheets(sheet, hand), plans={})
    name = card["name"] + a.tag
    (OUT/f"{name}.sheet.json").write_text(L.canon(sheet), encoding="utf-8", newline="\n")
    for target, tsheet in (("generated", sheet), ("hand", hand)):
        for lowerable in (True, False):
            tag = f"{target}_{'lowerable' if lowerable else 'shelfbest'}"
            Tp = Trace()
            plan, orders = derive_plan(tsheet, card, Tp, lowerable, not a.no_port_match)
            e2, warn, sc = L.check_plan(plan, tsheet, L.check_sheet(tsheet)[1])
            (OUT/f"{name}.{tag}.plan.json").write_text(L.canon(plan), encoding="utf-8", newline="\n")
            entry = dict(errors=e2, door_warnings=len(warn), score=sc, orders=orders, trace=Tp,
                         vs_hand={p.name: compare_plans(plan, json.loads(p.read_text(encoding="utf-8"))) for p in a.hand_plans})
            print(f"plan {tag}: errors {len(e2)}, door warnings {len(warn)}, score {sc}")
            for p, rows in entry["vs_hand"].items():
                print(f"   vs {p}: {sum(r['same'] for r in rows)} of {len(rows)} lines identical")
            if a.clash and lowerable:
                entry["clash"], board = clash_run(tsheet, plan, a.mutants)
                (OUT/f"{name}.{tag}.board.json").write_text(json.dumps(board, indent=1) + "\n", encoding="utf-8")
                st = [c["status"] for c in entry["clash"]["clashes"]]
                print(f"   clashes: {st.count('pass')} pass, {st.count('fail')} fail, {st.count('not runnable')} not runnable")
            report["plans"][tag] = entry
    if a.clash:   # the generated sheet's clashes on the hand two-cords board, and the hand sheet's on the generated board
        from volumes.lower import lower_twowant
        from volumes import clash
        hb, _ = lower_twowant(hand, json.loads(a.hand_plans[0].read_text(encoding="utf-8")))
        res = clash.clashes(sheet, hb)
        report["generated_sheet_on_hand_board"] = [dict(want=r["want"], status=r["status"], worst=r.get("worst"),
                                                        why=r.get("why")) for r in res]
        st = [r["status"] for r in res]
        print(f"generated sheet's clashes on the hand two-cords board: {st.count('pass')} pass, {st.count('fail')} fail")
        if a.mutants:
            report["mutants_generated_sheet"] = clash.mutation_report(sheet, hb)
            report["mutants_hand_sheet"] = clash.mutation_report(hand, hb)
    report["sheet_trace"] = T
    (OUT/f"{name}.report.json").write_text(json.dumps(report, indent=1, default=str) + "\n", encoding="utf-8")
    same = sum(r["same"] for r in report["sheet_vs_hand"]["wants"])
    print(f"sheet vs hand: {same} of {len(report['sheet_vs_hand']['wants'])} want lines identical in function and wiring; "
          f"{sum(r['same'] for r in report['sheet_vs_hand']['ports'])} of {len(report['sheet_vs_hand']['ports'])} ports identical")
    return 0


def other_body(a, card, sheet, T):
    """A body without a lowering template: sheet + plan, ladder check with and without the extra vocabulary, and a
    line-by-line comparison with the hand reference autobrain/bodies/<name>.hand.json."""
    name = card["name"]
    e0, _ = L.check_sheet(sheet)
    L.FUNCTIONS.update(EXTRA_FUNCTIONS)
    e1, lines = L.check_sheet(sheet)
    print(f"generated sheet: {len(lines)} want lines; ladder check errors {len(e0)} as merged, {len(e1)} with "
          f"{sorted(EXTRA_FUNCTIONS)} added", *sorted(set(e0)), sep="\n  ")
    tag = f"{name}{'' if a.rules == 'general' else '.' + a.rules}{a.tag}"
    (OUT/f"{tag}.sheet.json").write_text(L.canon(sheet), encoding="utf-8", newline="\n")
    Tp = Trace()
    plan, orders = derive_plan(sheet, card, Tp, False, not a.no_port_match)
    e2, warn, sc = L.check_plan(plan, sheet, lines)
    (OUT/f"{tag}.plan.json").write_text(L.canon(plan), encoding="utf-8", newline="\n")
    print(f"plan: errors {len(e2)}, door warnings {len(warn)}, score {sc}", *e2, sep="\n  ")
    ref = a.card.with_name(f"{name}.hand.json")
    rows = []
    if ref.is_file():
        hand = json.loads(ref.read_text(encoding="utf-8"))
        g = {w: (ln["does"], tuple(ln.get("senses", [])), tuple(ln["acts"])) for w, ln in lines.items()}
        gp = {r["want"]: [view(b) for b in r["by"]] for r in plan["lines"]}
        for h in hand["lines"]:
            got = g.get(h["want"])
            rows.append(dict(want=h["want"], hand=[h["does"], h["senses"], h["acts"]], generated=list(got) if got else None,
                             line_same=bool(got) and got == (h["does"], tuple(h["senses"]), tuple(h["acts"])),
                             hand_by=h["by"], generated_by=gp.get(h["want"])))
        extra = sorted(set(g) - {h["want"] for h in hand["lines"]})
        print(f"vs hand reference: {sum(r['line_same'] for r in rows)} of {len(rows)} hand lines recovered; "
              f"{len(extra)} generated lines the hand design lacks {extra}")
        for r in rows:
            print(f"  {'same' if r['line_same'] else 'MISS'}  {r['want']:28} hand {r['hand_by']}  generated {r['generated_by']}")
    rep = dict(card=a.card.name, rules=a.rules, sheet_errors_as_merged=e0, sheet_errors_extended=e1, plan_errors=e2,
               door_warnings=warn, score=sc, orders=orders, vs_hand=rows, sheet_trace=T, plan_trace=Tp)
    (OUT/f"{tag}.report.json").write_text(json.dumps(rep, indent=1, default=str) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())

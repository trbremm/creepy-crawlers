"""Sheet rules for bodies with more than one gait, an arrow sense, something to keep off and a cost table.

Added 2026-12-13 for the pillbug (thread "Redesign the pillbug through the compiler", claude:in2zza), written
before the hand pillbug brain was read (log 2026-12-13 16:28). `extend(card, sheet, T)` adds want lines to the sheet
that autobrain/design.py derived and returns the numbers the rules computed (thresholds, gains), so that a runnable
brain can read them instead of a person typing them.

Rules (each general in intent; measured only where the trace says so):
  G1c  approach + an arrow sense            -> turn_toward (the arrow already is the bearing)
  G7   keep off + a directional sense       -> turn away from the pressed side, added to the steer
  G8   several gaits + a cost table         -> one choose line; cue = the sense that reports the cause of the
                                               cost difference (L120); threshold from the costs
  G9   a choice with a one-off cost         -> hold (no dithering at the tipping point)
  G10  a need with an arrival sense         -> stop when it fires
  G11  a lead sense for the same cause      -> the choice reads the lead sense
  blind costs (no sense for the cause)      -> no line; an oracle test order (L80)
"""
import math

from design import port   # noqa: E402  (run through design.py, which puts autobrain/ on the path)

FUNCTIONS = {"turn_away": dict(jobs=("steer",), ops=("mirror_y",)), "arrive": dict(jobs=("gate",), ops=("switch",))}


def extend(card, sheet, T):
    tick, nums = card["tick_ms"], card["numbers"]
    root = sheet["scope"]
    head = next(s for s in root["scopes"] if s["id"] == "head")
    smax = nums["steer_max"]
    out = dict(card=card["name"], steer_max=smax)
    senses = card["senses"]
    reports = lambda what: [n for n, s in senses.items() if s.get("reports") == what and not s.get("optional")]  # noqa: E731

    def steer_port():
        root["ports"].setdefault("s", port("internal", "dip", [-smax, smax], "steer: + = turn left", tick))

    for need in card["needs"]:
        name, sense = need["sensed_by"], senses[need["sensed_by"]]
        # G1c: the arrow is already the bearing in the body's frame: steer by its angle
        if need.get("approach") and sense["code"] == "arrow":
            steer_port()
            a = sense["range"][1]/2
            head["wants"].append(dict(
                id="turn", does="turn_toward", senses=[name], acts=["s"],
                clash=dict(situations=[{name: [a, a], "tick": 0}, {name: [a, -a], "tick": 0}, {name: [-a, a/10], "tick": 0}],
                           expect=[dict(port="s", tick=2, case=0, interval=[0.05, smax], reads="sign"),
                                   dict(port="s", tick=2, case=1, interval=[-smax, -0.05], reads="sign"),
                                   dict(port="s", tick=2, case=2, interval=[0.5*smax, smax], reads="magnitude")],
                           rules_out=f"turning away from the {need['what']}; a weak turn when the {need['what']} is behind"),
                paraphrases=dict(keep=f"Turn toward where the {need['what']} smells stronger.",
                                 change=f"Turn toward where the {need['what']} smells weaker.")))
            out["turn"] = dict(sense=name, rule="steer = angle of the arrow / pi, clipped to steer_max", gain=1/math.pi)
            T.add("G1c approach (arrow)", "L98 (an arrow port carries direction); shelf job angle",
                  f"need {need['what']} + arrow sense {name} -> turn_toward ({name}->s)", "inferred: new rule for this body")
        # G7: keep off: turn away from the pressed side
        if need.get("approach") is False and not need.get("economy") and "mirror" in sense.get("layout", ""):
            steer_port()
            root["ports"]["s_off"] = port("internal", "dip", [-2*smax, 2*smax],
                                          f"steer away from the {need['what']}: + = turn left", tick)
            n = sense["size"]
            left = [1.0 if i % 2 == 0 else 0.0 for i in range(n)]
            right = [0.0 if i % 2 == 0 else 1.0 for i in range(n)]
            head["wants"].append(dict(
                id="keep_off", does="turn_away", senses=[name], acts=["s_off"],
                clash=dict(situations=[{name: left, "tick": 0}, {name: right, "tick": 0}, {name: [0.0]*n, "tick": 0}],
                           expect=[dict(port="s_off", tick=2, case=0, interval=[-2*smax, -smax], reads="magnitude"),
                                   dict(port="s_off", tick=2, case=1, interval=[smax, 2*smax], reads="magnitude"),
                                   dict(port="s_off", tick=2, case=2, interval=[-0.05, 0.05], reads="magnitude")],
                           rules_out=f"turning into the {need['what']}, or a push too weak to outvote the steer"),
                paraphrases=dict(keep=f"Turn away from the side that touches a {need['what']}.",
                                 change=f"Turn toward the side that touches a {need['what']}.")))
            head["wants"].append(dict(
                id="steer_sum", does="add", senses=["s", "s_off"], acts=["s_all"],
                clash=dict(situations=[{"s": smax, "s_off": -2*smax, "tick": 0}],
                           expect=[dict(port="s_all", tick=1, case=0, interval=[-smax, -0.5*smax], reads="magnitude")],
                           rules_out=f"a steer toward the shelter that wins against a touched {need['what']}"),
                paraphrases=dict(keep="Avoiding wins over heading home.", change="Heading home wins over avoiding.")))
            root["ports"]["s_all"] = port("internal", "dip", [-smax, smax], "the steer the body follows", tick)
            out["keep_off"] = dict(sense=name, gain=2*smax,
                                   rule="s_off = gain x (mean pressure on the right - mean pressure on the left)")
            T.add("G7 keep off", "L37 (mirror sides); L60 (cross row with the other want on)",
                  f"need to keep off {need['what']} + mirror sense {name} -> turn_away, added to the steer with gain "
                  f"{2*smax} (outvotes steer_max {smax} at full pressure)", "inferred: new rule; the gain is a rule, not a fit")
        # G10: arrive
        if need.get("arrive"):
            root["ports"]["go"] = port("internal", "dip", [0, 1], "1 = keep moving, 0 = stop and open", tick)
            head["wants"].append(dict(
                id="arrive", does="arrive", senses=[need["arrive"]], acts=["go"],
                clash=dict(situations=[{need["arrive"]: 1, "tick": 0}, {need["arrive"]: 0, "tick": 0}],
                           expect=[dict(port="go", tick=1, case=0, interval=[0, 0.1], reads="magnitude"),
                                   dict(port="go", tick=1, case=1, interval=[0.9, 1], reads="magnitude")],
                           rules_out=f"moving on once under the {need['what']}"),
                paraphrases=dict(keep=f"Stop when under the {need['what']}.", change=f"Speed up when under the {need['what']}.")))
            T.add("G10 arrive", "a need is over when its own sense says so",
                  f"need {need['what']} has arrival sense {need['arrive']} -> arrive ({need['arrive']}->go)", "inferred")

    # G8: economy: several gaits, one cost table -> choose
    gaits, costs = card["body"].get("gaits", []), nums.get("costs")
    eco = next((n for n in card["needs"] if n.get("economy")), None)
    if len(gaits) > 1 and costs and eco:
        switch = costs["curl_once"]
        base = costs["walk_per_m"] - costs["roll_per_m"]
        break_even = {"smooth": switch/base}
        cues = []
        for cause, extra in costs.get("roll_extra_per_m", {}).items():
            sensed = reports(cause)
            saving = base - extra
            break_even[cause] = switch/saving if saving > 0 else math.inf
            cues.append(dict(cause=cause, senses=sensed, saving_per_m=round(saving, 4)))
        # G11: among the senses for one cause, the one further ahead leads; the one under the body confirms
        cue = cues[0] if cues else None
        lead = next((s for s in (cue or {}).get("senses", []) if senses[s].get("at") == "head"), None)
        under = next((s for s in (cue or {}).get("senses", []) if senses[s].get("at") == "body"), None)
        dist = next((n for n, s in senses.items() if s["code"] == "dip" and "distance" in s["sign"]), None)
        reads = [x for x in (lead, under, dist) if x]
        root["ports"]["roll_want"] = port("internal", "dip", [0, 1], "1 = rolling pays from here, 0 = walking pays", tick)
        far = round(math.exp(-1.5), 3)
        near = round(math.exp(-break_even["smooth"]/2), 3)
        head["wants"].append(dict(
            id="gait", does="choose", senses=reads, acts=["roll_want"],
            clash=dict(situations=[{dist: far, **({under: 0} if under else {}), "tick": 0},
                                   {dist: near, **({under: 0} if under else {}), "tick": 0}],
                       expect=[dict(port="roll_want", tick=2, case=0, interval=[0.9, 1], reads="magnitude"),
                               dict(port="roll_want", tick=2, case=1, interval=[0, 0.1], reads="magnitude")],
                       rules_out="curling when the way left is too short to earn the curl back; never rolling"),
            params=dict(break_even_m={k: (round(v, 3) if math.isfinite(v) else None) for k, v in break_even.items()}),
            paraphrases=dict(keep="Roll when the way left is long enough to earn back the cost of curling.",
                             change="Roll only when the shelter is near.")))
        # C6 (added after the wrong-build count: a gait that ignored the ground passed every clash): one clash row
        # per cost cause the choice can sense, through each sense that reports it.
        gait_line = head["wants"][-1]
        for c in cues:
            if c["saving_per_m"] < 0:
                for s_name in (under, lead):
                    if not s_name:
                        continue
                    full = [1.0]*senses[s_name]["size"] if senses[s_name]["size"] > 1 else 1.0
                    gait_line["clash"]["situations"].append({dist: far, s_name: full, "tick": 0})
                    gait_line["clash"]["expect"].append(dict(port="roll_want", tick=2, case=len(gait_line["clash"]["situations"]) - 1,
                                                             interval=[0, 0.1], reads="magnitude"))
                gait_line["clash"]["rules_out"] += f"; rolling onto {c['cause']} when that costs more than walking"
        root["ports"]["curl_cmd"] = port("internal", "dip", [0, 1], "the gait the body is committed to", tick)
        head["wants"].append(dict(
            id="commit", does="hold", senses=["roll_want"], acts=["curl_cmd"],
            clash=dict(situations=[{"roll_want": 1, "tick": 0, "then": {"roll_want": 0.5, "tick": 5}},
                                   {"roll_want": 0, "tick": 0, "then": {"roll_want": 0.5, "tick": 5}}],
                       expect=[dict(port="curl_cmd", tick=10, case=0, interval=[0.9, 1], reads="magnitude"),
                               dict(port="curl_cmd", tick=10, case=1, interval=[0, 0.1], reads="magnitude")],
                       rules_out="a gait that flips back at the tipping point (the dithering of PR 329)"),
            paraphrases=dict(keep="Stay in the gait you chose until the other clearly pays.",
                             change="Change gait whenever the balance tips.")))
        out["gait"] = dict(
            reads=reads, lead=lead, under=under, distance_from=dist, switch_cost=switch,
            break_even_m={k: (v if math.isfinite(v) else None) for k, v in break_even.items()},
            rule="curl when (walk rate - roll rate on the ground sensed) x distance left > switch cost; once curled, "
                 "open only when (roll rate on the ground sensed - walk rate) x distance left > 0 or on arrival",
            rates=dict(walk=costs["walk_per_m"], roll_smooth=costs["roll_per_m"],
                       roll_by_cause={c: costs["roll_per_m"] + e for c, e in costs.get("roll_extra_per_m", {}).items()}),
            hold=dict(up=0.75, down=0.25, rule="a latch: on above up, off below down (G9)"))
        T.add("G8 economy", "L120 (a cost changes the choice only through a sense of its cause)",
              f"gaits {gaits} + cost table -> choose ({', '.join(reads)} -> roll_want); break-even "
              + ", ".join(f"{k} {v:.2f} m" for k, v in break_even.items() if math.isfinite(v)),
              "inferred: the threshold is arithmetic on the card's costs; not yet run")
        T.add("G9 commit", "PR 329 (medium slopes dither at the tipping point); L72 (a choice needs a ring-wide mean)",
              "a choice with a one-off switching cost -> hold (roll_want -> curl_cmd)", "inferred from one creature")
        if lead:
            T.add("G11 lead sense", "L100 (deadlines): a sense ahead of the body buys time",
                  f"{lead} (ahead) and {under} (under the body) report the same cause -> the choice reads {lead} first",
                  "inferred")
        for cause, why in costs.get("blind", {}).items():
            opt = [n for n, s in senses.items() if s.get("reports") == cause and s.get("optional")]
            out.setdefault("blind", []).append(dict(cause=cause, optional_sense=opt))
            T.add("blind cost", "L120, L80 (oracle first)",
                  f"cost cause '{cause}' has no fitted sense ({why}) -> no want line. Test order: run with perfect "
                  f"knowledge of the {cause}; fit {opt or 'a sense'} only if the oracle changes the outcome",
                  "procedure; not a line")
    return out

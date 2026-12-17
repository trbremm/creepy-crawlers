"""Pandora retrofits old creatures: the local hive writes the cause chain an experiment genome lacks.

Owner, 2026-12-17 01:33-01:35 CET: "I want to improve retrofitting still" / "The hive doing that locally would be
amazing" / "That probably requires formalizing old experiments and toys with a new current descriptor format that
the whole project uses" / "A project genome? An experiment genome?" / "Turtles all the way!"

    python -m pandora grow "Retrofit the fly with the hive" --test retrofit --out spawn/local/retrofit-1
    python -m pandora grow "Retrofit every old creature with the hive" --test retrofit --out spawn/local/retrofit-2
    python -m pandora verify spawn/local/retrofit-1

What each role does. Pandora (this file) reads the experiment genomes (genome/experiments/), keeps the request,
splits the translation into small questions and checks every answer against the card. The hive is the translator:
for each sense on a body card it is asked which sense or action on the same card most directly makes it change
(then: anything else?), and for each need whether it is a thing to go to, to avoid, or a value to hold. Every
answer is fenced by a grammar of the card's own names, so the hive cannot write code, a want line or a number.
The designer's rules (autobrain/causal/rules.py) grow want lines from that chain, and the lines are matched with
the hand brain (autobrain/causal/regrow.py). No creature runs here, so no model is ever in a creature's loop.

Arms, all on the same card and the same questions: before (the merged designer, no chain), hive, Pandora's rule
(word overlap between descriptions, no model), chance (legal answers drawn at random, 200 draws, fixed seed), and
the blind Claude overlays of PR 393 with their no-chain control. When the hive cannot answer (no model on this
machine) the question falls back to Pandora's rule and the call is recorded as unanswered, so the hive arm equals
the rule arm and the receipt says so.
"""
import hashlib
import json
import random
import re
import sys
from pathlib import Path

from . import creature

OP = "pandora/retrofit.py"
ROOT = creature.ROOT
SYSTEM = ("You read the description of an animal's body. Answer with exactly one name from the list given. "
          "No explanation.")
DRAWS = 200
SOURCES = (OP, "genome/experiments.py", "autobrain/causal/rules.py", "autobrain/causal/regrow.py",
           "autobrain/design.py", "autobrain/gaits.py", "bestiary/grow.py")


def _paths():
    for p in (ROOT/"autobrain/causal", ROOT/"autobrain", ROOT/"bestiary", ROOT):
        if str(p) not in sys.path:
            sys.path.insert(0, str(p))


def sources():
    files = list(SOURCES) + sorted(str(p.relative_to(ROOT)).replace("\\", "/")
                                  for p in (ROOT/"genome/experiments").glob("*.experiment.json"))
    return {p: hashlib.sha256((ROOT/p).read_bytes().replace(b"\r\n", b"\n")).hexdigest() for p in files}


def save(folder, key, value):
    with (Path(folder)/(key+".json")).open("x", encoding="utf-8", newline="\n") as f:
        json.dump(value, f, indent=1, sort_keys=True, ensure_ascii=False); f.write("\n")


def load(folder, key):
    return json.loads((Path(folder)/(key+".json")).read_text(encoding="utf-8"))


def candidates():
    """Experiment genomes the route can retrofit: a body card, a hand brain to compare with."""
    from genome.experiments import genomes
    return {n: g for n, g in genomes().items() if g.get("body") and g.get("hand")}


def chosen(goal):
    names = candidates()
    words = set(re.findall(r"[a-z]+", goal.lower()))
    alias = {"grasshopper": "hopper", "walker": "biped", "human": "biped", "ball": "bolt", "sphero": "bolt",
             "bug": "libbug", "critters": "libbug"}
    picked = [n for n in names if n in words] + [alias[w] for w in words if w in alias and alias[w] in names]
    return sorted(set(picked)) or sorted(names)


# ---------------------------------------------------------------- the questions, from the card alone
def describe(name, spec):
    keep = [str(spec.get(k)) for k in ("code", "reports", "at", "layout", "sign") if spec.get(k)]
    return f"{name}: " + "; ".join(keep)[:220]


def questions(card):
    """Every question the translation needs, with its legal answers. Nothing here depends on the hand brain."""
    senses, actions = list(card["senses"]), list(card["actions"])
    qs = []
    for s in senses:
        options = [x for x in senses + actions if x != s] + ["none"]
        qs.append(dict(kind="mover", sense=s, options=options,
                       ask=f"Which one of these most directly makes '{s}' change? Answer none if nothing listed does."))
    for i, n in enumerate(card.get("needs", [])):
        qs.append(dict(kind="need", need=i, what=n.get("what"), options=["approach", "avoid", "keep"],
                       ask=f"For the need '{n.get('what')}': does the animal go toward it (approach), get away from "
                           f"it (avoid), or hold a value of its own body (keep)?"))
    return qs


def context(card):
    return dict(animal=card.get("sentence"),
                senses=[describe(k, v) for k, v in card["senses"].items()],
                actions=[describe(k, v) for k, v in card["actions"].items()],
                needs=[dict(what=n.get("what"), sensed_by=n.get("sensed_by")) for n in card.get("needs", [])])


def grammar(options):
    return "root ::= " + " | ".join(f'"{o}"' for o in options)


# ---------------------------------------------------------------- Pandora's own rule (no model): word overlap
def _words(text):
    return {w for w in re.findall(r"[a-z]{3,}", text.lower())} - {"the", "and", "for", "with", "per", "one", "its"}


def rule_answer(card, q):
    if q["kind"] == "need":
        n = card["needs"][q["need"]]
        if n.get("approach") is True:
            return "approach"
        return "keep" if n.get("sensed_by") else "avoid"
    allspec = {**card["senses"], **card["actions"]}
    me = _words(q["sense"] + " " + json.dumps(card["senses"][q["sense"]]))
    best, score = "none", 0
    for o in q["options"][:-1]:
        s = len(me & _words(o + " " + json.dumps(allspec[o])))
        if s > score:
            best, score = o, s
    return best


def second_question(q, first):
    return dict(kind="mover2", sense=q["sense"], options=[o for o in q["options"] if o != first],
                ask=f"Besides '{first}', which one of these also directly makes '{q['sense']}' change? "
                    f"Answer none if nothing else does.")


def overlay(card, answer):
    """Turn answers into a body-card overlay (autobrain/causal/GRAMMAR.md). `answer(q)` returns a legal option."""
    moved, needs, log = {}, [], []
    for q in questions(card):
        a = answer(q)
        log.append(dict(q=q.get("sense") or q.get("what"), kind=q["kind"], a=a))
        if q["kind"] == "mover":
            if a == "none":
                continue
            moved.setdefault(q["sense"], []).append({"by": a})
            q2 = second_question(q, a)
            b = answer(q2)
            log.append(dict(q=q["sense"], kind="mover2", a=b))
            if b != "none":
                moved[q["sense"]].append({"by": b})
        else:
            n = dict(card["needs"][q["need"]])
            sense = n.get("sensed_by")
            if a == "keep" and sense in card["senses"]:
                code = card["senses"][sense].get("code")
                needs.append({"what": n["what"], "keep": sense, "at": [0, 0] if code in ("arrow", "pair") else 0})
            elif a in ("approach", "avoid") and sense:
                needs.append({"what": n["what"], "sensed_by": sense, "approach": a == "approach"})
            else:
                needs.append({"what": n["what"], "sensed_by": None, "approach": False})
    return dict(format="body-card-overlay", version=1, name=card["name"], moved_by=moved, needs=needs,
                cannot_say=[]), log


# ---------------------------------------------------------------- regrow and compare
def score(card, hand, ov):
    import regrow as R
    import rules
    base, _ = R.before_lines(card)
    served = [n["what"] for n in ov["needs"] if base and n.get("approach") is True
              and any(n.get("sensed_by") in l["senses"] for l in base)]
    lines, _ = rules.grow(card, ov, skip_needs=served)
    m = R.match(base + lines, hand, card)
    return dict(match=m["match"], wiring_only=m["wiring_only"], grown=m["grown"], unmatched=m["unmatched_grown"],
                marks=m["marks"])


def creature_row(name, g, ask):
    _paths()
    import regrow as R
    card = json.loads((ROOT/g["body"]).read_text(encoding="utf-8"))
    hand = json.loads((ROOT/g["hand"]).read_text(encoding="utf-8"))["lines"]
    ctx = json.dumps(context(card), ensure_ascii=False)
    asked = dict(n=0, answered=0, refused=0)

    def hive(q):
        asked["n"] += 1
        try:
            raw = ask(SYSTEM, ctx + "\n\nQuestion: " + q["ask"] + "\nNames: " + ", ".join(q["options"]), 16,
                      grammar=grammar(q["options"])).strip()
        except Exception:      # no model here, or it failed: recorded by the Recorder as no answer
            return rule_answer(card, q) if q["kind"] != "mover2" else "none"
        if raw not in q["options"]:
            asked["refused"] += 1
            return rule_answer(card, q) if q["kind"] != "mover2" else "none"
        asked["answered"] += 1
        return raw

    def rule(q):
        return rule_answer(card, q) if q["kind"] != "mover2" else "none"

    base, stopped = R.before_lines(card)
    row = dict(name=name, hand_lines=len(hand), questions=len(questions(card)))
    row["before"] = dict(match=R.match(base, hand, card)["match"], grown=len(base), stopped=stopped)
    hive_ov, hive_log = overlay(card, hive)
    row["hive"] = score(card, hand, hive_ov)
    row["hive_asked"] = dict(asked)
    rule_ov, _ = overlay(card, rule)
    row["rule"] = score(card, hand, rule_ov)
    rng = random.Random(f"retrofit:{name}")
    scored = [score(card, hand, overlay(card, lambda q: rng.choice(q["options"]))[0]) for _ in range(DRAWS)]
    draws = sorted(d["match"] for d in scored)
    row["chance"] = dict(mean=round(sum(draws)/len(draws), 2), p95=draws[int(0.95*len(draws))], max=draws[-1],
                         at_least_hive=sum(d >= row["hive"]["match"] for d in draws),
                         unmatched_mean=round(sum(d["unmatched"] for d in scored)/len(scored), 2))
    blind_path = ROOT/f"autobrain/causal/overlays/{name}.overlay.json"
    if blind_path.exists():
        blind = json.loads(blind_path.read_text(encoding="utf-8"))
        row["blind"] = score(card, hand, blind)

        def asked_blind(q):       # the blind writer's answers squeezed into these questions: a perfect translator's ceiling
            if q["kind"] in ("mover", "mover2"):
                movers = [x["by"] for x in blind["moved_by"].get(q["sense"], []) if x["by"] in q["options"]]
                k = 0 if q["kind"] == "mover" else 1
                return movers[k] if len(movers) > k else "none"
            for n in blind["needs"]:
                if n.get("what") == q["what"]:
                    return "keep" if "keep" in n else ("approach" if n.get("approach") is True else "avoid")
            return rule_answer(card, q)
        row["blind_asked"] = score(card, hand, overlay(card, asked_blind)[0])
        # agreement of hive links with the blind writer's links (nearest-cause pairs)
        bl = {(s, x["by"]) for s, xs in blind["moved_by"].items() for x in xs}
        hl = {(s, x["by"]) for s, xs in hive_ov["moved_by"].items() for x in xs}
        row["links"] = dict(hive=len(hl), blind=len(bl), shared=len(hl & bl))
    return row, hive_ov, hive_log


def candidate(name, g, row):
    """The experiment genome Pandora offers back: lines the hive's chain regrows are marked, nothing else changes."""
    out = json.loads(json.dumps(g))
    marks = row["hive"]["marks"]
    for link, mark in zip(out["links"], marks):
        if mark == 2 and link.get("grows_from") is None:
            link["grows_from"] = "card+hive-causes"
    return out


def run(goal, ask, emit):
    names = chosen(goal)
    gs = candidates()
    emit("plan", dict(request=goal, creatures=names, arms=["before", "hive", "rule", "chance", "blind", "blind_asked"],
                      draws=DRAWS, fixed_before_run="log 2026-12-17 retrofit prediction entry",
                      hive_role="translator: card names only, under a grammar; never sees the hand brain"))
    rows, overlays, logs, offers = [], {}, {}, {}
    for n in names:
        row, ov, log = creature_row(n, gs[n], ask)
        rows.append(row); overlays[n] = ov; logs[n] = log
        offers[n] = candidate(n, gs[n], row)
    tot = {arm: sum(r[arm]["match"] for r in rows) for arm in ("before", "hive", "rule")}
    tot.update({arm+"_unmatched": sum(r[arm]["unmatched"] for r in rows) for arm in ("hive", "rule")})
    tot["chance_unmatched_mean"] = round(sum(r["chance"]["unmatched_mean"] for r in rows), 2)
    tot["blind_unmatched"] = sum(r["blind"]["unmatched"] for r in rows if "blind" in r)
    tot["chance_mean"] = round(sum(r["chance"]["mean"] for r in rows), 2)
    tot["blind"] = sum(r["blind"]["match"] for r in rows if "blind" in r)
    tot["blind_asked"] = sum(r["blind_asked"]["match"] for r in rows if "blind_asked" in r)
    tot["hand_lines"] = sum(r["hand_lines"] for r in rows)
    tot["hive_answered"] = sum(r["hive_asked"]["answered"] for r in rows)
    tot["hive_asked"] = sum(r["hive_asked"]["n"] for r in rows)
    emit("overlays", overlays)
    emit("answers", logs)
    emit("offers", offers)
    by = "hive" if tot["hive_answered"] else "Pandora's rule (the hive did not answer on this machine)"
    return dict(status="offered", totals=tot, creatures=rows, translator=by,
                limits=["line matches, not a live body", "one translator run, temperature 0",
                        "the hive sees card descriptions only; part/through and keep targets are not asked"])


def grow(goal, out):
    from . import hive
    from .development import Recorder
    folder = Path(out); folder.mkdir(parents=True, exist_ok=False)
    ctx = dict(operation=OP, request=goal, origin="owner", sources=sources(), model=hive.MODEL)
    save(folder, "request", ctx)
    reader = Recorder(folder, hive.consult)
    result = run(goal, reader, lambda k, v: save(folder, k, v))
    save(folder, "result", result)
    receipt = dict(digest=creature.digest([ctx, [{k: c.get(k) for k in ("prompt", "raw", "error")} for c in reader.calls],
                                           result]), totals=result["totals"], translator=result["translator"],
                   hive_calls=len(reader.calls), hive_answered=sum(1 for c in reader.calls if "raw" in c))
    save(folder, "verified", receipt)
    return receipt


def verify(folder):
    """Replay from the saved answers with no model: same sources, same answers, same overlays, same counts."""
    folder = Path(folder); ctx = load(folder, "request")
    if ctx["operation"] != OP:
        raise ValueError("Not a retrofit receipt")
    if ctx["sources"] != sources():
        changed = sorted(k for k in set(ctx["sources"]) | set(sources()) if ctx["sources"].get(k) != sources().get(k))
        raise ValueError("Changed sources: " + ", ".join(changed))
    calls = sorted(folder.glob("call-*.json"), key=lambda p: int(p.stem.split("-")[1]))

    def replay(role, prompt, limit, **options):
        if not calls:
            raise ValueError("no recorded hive answer")
        row = json.loads(calls.pop(0).read_text(encoding="utf-8"))
        if row["prompt"] != prompt:
            raise ValueError("A different question than the one recorded")
        if "raw" not in row:
            raise ValueError(row.get("error", "no answer"))
        return row["raw"]

    fresh = {}
    result = run(ctx["request"], replay, lambda k, v: fresh.__setitem__(k, v))
    for k, v in fresh.items():
        if creature.digest(json.loads(json.dumps(v))) != creature.digest(load(folder, k)):
            raise ValueError("Changed evidence: " + k)
    if creature.digest(json.loads(json.dumps(result))) != creature.digest(load(folder, "result")):
        raise ValueError("Changed result")
    return dict(verified=True, model_calls=0, totals=result["totals"], translator=result["translator"])

"""The bestiary as genomes: write each creature as a body card, grow it back, compare with the hand design.

Owner 2026-12-13: `RESEARCH: Genomic version of the bestiary`. Nothing is trained and nothing is random.

For every creature that has a truthful body card (autobrain/bodies/<name>.body.json) and a hand reference
(<name>.hand.json, the brain as a person wired it, written as want lines):

  1. strict   `cue vet -d '#Body'` on the truthful card (skipped, and said so, if no cue binary is found)
  2. grow     the designer as merged (autobrain/design.py rules, + gaits.py) writes want lines from the card
  3. compare  hand lines recovered, exactly (same want, verb, senses, acts) and by function (same verb)
  4. bend     the rival "only a word is missing": force the card into the schema's own words by fixed rules
              (every bend is recorded), then grow and compare again
  5. beat     the body's rhythm as a pulse gene (#Genome, volumes/genome.py) or, where that cannot say it,
              as a vernier gene (#VernierGene, vernier/grow.py); grown and replayed in the scalar engine
  6. genome   bestiary/genomes/<name>.genome.json: what the creature is born with, by reference

    python bestiary/grow.py                # all creatures -> bestiary/results/table.json, docs/bestiary/genomes.js
    CUE=/path/to/cue python bestiary/grow.py

It reads autobrain/, volumes/ and vernier/ and changes nothing in them.
"""
import copy
import json
import os
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT/"autobrain"))

import design                                   # noqa: E402  (autobrain/design.py)
import gaits                                    # noqa: E402  (autobrain/gaits.py)
from volumes import genome as pulse, ladder as L  # noqa: E402
from vernier import grow as vernier             # noqa: E402

BODIES = ROOT/"autobrain"/"bodies"
HERE = Path(__file__).resolve().parent
SCHEMA = ROOT/"autobrain"/"dna"/"schema.cue"
CODES = ("ring", "pair", "dip", "arrow")

# name, card, page on the site, plain title
CREATURES = [
    ("fish", "fish", "water/", "The two-want fish"),
    ("libbug", "libbug", "critters/", "The library bug"),
    ("pillbug", "pillbug_motor", "pillbug/", "The pillbug"),
    ("hopper", "hopper", "hopper/", "The peering grasshopper"),
    ("spider", "spider", "spider/", "The web spinner"),
    ("fly", "fly", "fly/", "The fruit fly"),
    ("bolt", "bolt", "bolt/", "BOLT, the rolling ball"),
    ("biped", "biped", "biped/", "The walking human"),
    ("tentacle", "tentacle", "tentacle/", "The tentacle"),
]


# second rhythms the cards can only mention under cannot_say (the card has one beat_ticks)
OTHER_BEATS = {"hopper": [("peering sway", 72)], "bolt": [("thumper beat in the world", 50)]}

# what kind of thing a cannot_say entry is about, by the first matching word in its field
KINDS = [("need", "needs"), ("beat", "time"), ("tick", "time"), ("rate", "time"), ("delay", "time"),
         ("body.", "body plan"), ("senses", "senses and actions"), ("actions", "senses and actions"),
         ("steer_max", "numbers")]


def kind(field):
    return next((k for word, k in KINDS if word in field), "other")


# ------------------------------------------------------------------ the schema as a judge

def cue_bin():
    return os.environ.get("CUE") or shutil.which("cue")


def loosened_schema():
    """The schema plus the fields the designer already reads from the pillbug card (gaits, arrive, economy):
    the pillbug's own card fails the merged schema on exactly those."""
    text = SCHEMA.read_text(encoding="utf-8")
    text = text.replace('\twhat:      string\n', '\twhat:      string\n\tarrive?:   string\n\teconomy?:  bool\n', 1)
    text = text.replace('\t\tlocomotion:        "undulate" | "walk"\n',
                        '\t\tlocomotion:        "undulate" | "walk"\n\t\tgaits?: [...string]\n', 1)
    f = Path(tempfile.mkdtemp())/"schema.cue"
    f.write_text(text, encoding="utf-8")
    return f


def vet(card, schema, definition="#Body"):
    """Distinct refused fields, or None when no cue binary is available."""
    exe = cue_bin()
    if not exe:
        return None
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp)/"card.json"
        f.write_text(json.dumps(card), encoding="utf-8")
        out = subprocess.run([exe, "vet", "-d", definition, str(schema), str(f)], capture_output=True, text=True)
    fields = []
    for line in (out.stdout + out.stderr).splitlines():
        if line and not line.startswith(" ") and ":" in line:
            field = line.split(":")[0].strip()
            if field not in fields:
                fields.append(field)
    return fields


# ------------------------------------------------------------------ growing and comparing

def grow(card):
    """Want lines the designer writes from a card: {want: (verb, senses, acts)}, or the reason it stopped."""
    T = design.Trace()
    try:
        sheet = design.derive_sheet(copy.deepcopy(card), T, "general")
        if len(card["body"].get("gaits", [])) > 1:
            design.EXTRA_FUNCTIONS.update(gaits.FUNCTIONS)
            gaits.extend(card, sheet, T)
    except Exception as err:                      # the designer was written for three bodies; say what stopped it
        return None, f"{type(err).__name__}: {err}"
    L.FUNCTIONS.update(design.EXTRA_FUNCTIONS)
    _, lines = L.check_sheet(sheet)
    return {w: (ln["does"], tuple(ln.get("senses", [])), tuple(ln["acts"])) for w, ln in lines.items()}, None


def fish_hand():
    """The fish's hand design is the ladder's own sheet, not a hand-reference file."""
    hand = json.loads((ROOT/"volumes/ladder/twowant2.sheet.json").read_text(encoding="utf-8"))
    _, lines = L.check_sheet(hand)
    return [dict(want=w, does=ln["does"], senses=list(ln.get("senses", [])), acts=list(ln["acts"]), by=[])
            for w, ln in lines.items()]


def compare(grown, hand):
    exact = sum(grown.get(h["want"]) == (h["does"], tuple(h["senses"]), tuple(h["acts"])) for h in hand)
    hv, gv = Counter(h["does"] for h in hand), Counter(v for v, _, _ in grown.values())
    by_verb = sum((hv & gv).values())
    left, marks = Counter(gv), []
    for h in hand:                                # per hand line: 2 regrown exactly, 1 same verb only, 0 not grown
        same = grown.get(h["want"]) == (h["does"], tuple(h["senses"]), tuple(h["acts"]))
        verb = left[h["does"]] > 0
        left[h["does"]] -= verb
        marks.append(2 if same else int(verb))
    return dict(grown=len(grown), exact=exact, by_verb=by_verb, extra=len(grown) - by_verb,
                extra_verbs=sorted((gv - hv).elements()), marks=marks)


# ------------------------------------------------------------------ the rival: bend the card into the schema's words

def bend(card):
    """Force a truthful card into the words #Body allows, by fixed rules. Returns the bent card and every bend."""
    c, bends = copy.deepcopy(card), []

    def say(field, was, now):
        bends.append(dict(field=field, was=was if isinstance(was, (int, float, str, bool, type(None))) else str(was)[:80],
                          now=now))

    b, nums = c["body"], c["numbers"]
    if b.get("head") != "front":
        say("body.head", b.get("head"), "front"); b["head"] = "front"
    if b.get("mirror") not in ("left-right", "none"):
        say("body.mirror", b.get("mirror"), "none"); b["mirror"] = "none"
    legs = next((a for a, x in c["actions"].items() if x.get("at") == "legs"), None)
    if b.get("locomotion") not in ("undulate", "walk"):
        now = "walk" if legs else "undulate"
        say("body.locomotion", b.get("locomotion"), now); b["locomotion"] = now
    if b["locomotion"] == "walk" and not legs:
        say("body.locomotion", "walk (no leg ring among the actions)", "undulate"); b["locomotion"] = "undulate"
    if b["locomotion"] == "walk":
        if not b.get("legs_per_segment"):
            say("body.legs_per_segment", b.get("legs_per_segment"), 2); b["legs_per_segment"] = 2
        want = b["segments"]*b["legs_per_segment"]
        for name in [n for n, a in c["actions"].items() if a.get("size") != want and n != legs]:
            say(f"actions.{name}", "an action that is not one entry per leg", "dropped"); del c["actions"][name]
        if c["actions"][legs].get("size") != want:
            say("body.segments", b["segments"], c["actions"][legs]["size"]//b["legs_per_segment"])
            b["segments"] = c["actions"][legs]["size"]//b["legs_per_segment"]
    else:
        b.pop("legs_per_segment", None)
        for k, v in (("wave_amp", 1.0), ("steer_gain", 1.0)):
            if not isinstance(nums.get(k), (int, float)):
                say(f"numbers.{k}", None, v); nums[k] = v
    for k in [k for k in b if k not in ("segments", "head", "mirror", "locomotion", "legs_per_segment", "gaits")]:
        say(f"body.{k}", b[k], "dropped"); del b[k]
    for group in ("senses", "actions"):
        for name, p in c[group].items():
            if p.get("code") not in CODES or not isinstance(p.get("size"), int):
                size = p.get("size") if isinstance(p.get("size"), int) else 1
                now = "dip" if size == 1 else "arrow" if size == 2 else "ring"
                say(f"{group}.{name}.code", p.get("code"), now); p["code"], p["size"] = now, size
            fixed = dict(pair=2, dip=1, arrow=2).get(p["code"], max(3, p["size"]))
            if p["size"] != fixed:
                say(f"{group}.{name}.size", p["size"], fixed); p["size"] = fixed
            r = p.get("range")
            if not (isinstance(r, list) and len(r) == 2 and all(isinstance(x, (int, float)) for x in r) and r[1] > r[0]):
                say(f"{group}.{name}.range", r, [0, 1]); p["range"] = [0, 1]
    kept = []
    for i, n in enumerate(c["needs"]):
        if n.get("sensed_by") not in c["senses"]:
            say(f"needs[{i}] {n.get('what')}", f"sensed by {n.get('sensed_by')}", "dropped"); continue
        if not isinstance(n.get("approach"), bool):
            say(f"needs[{i}].approach", n.get("approach"), True); n["approach"] = True
        for k in [k for k in n if k not in ("what", "sensed_by", "approach", "arousal", "arrive", "economy")]:
            say(f"needs[{i}].{k}", n[k], "dropped"); del n[k]
        if "arrive" in n and n["arrive"] not in c["senses"]:
            say(f"needs[{i}].arrive", n["arrive"], "dropped"); del n["arrive"]
        if n.get("arousal") not in (None, "while sensed"):
            say(f"needs[{i}].arousal", n["arousal"], "dropped"); del n["arousal"]
        kept.append(n)
    c["needs"] = kept
    beat = nums.get("beat_ticks")
    if not (isinstance(beat, int) and 4 <= beat and beat % 2 == 0):
        now = 16 if not isinstance(beat, int) else max(4, beat + beat % 2)
        say("numbers.beat_ticks", beat, now); nums["beat_ticks"] = now
    if not isinstance(nums.get("steer_max"), (int, float)):
        say("numbers.steer_max", nums.get("steer_max"), 1.0); nums["steer_max"] = 1.0
    for k in [k for k in c if k not in ("format", "version", "name", "sentence", "tick_ms", "written_by", "source",
                                         "body", "senses", "actions", "needs", "numbers")]:
        del c[k]                                  # cannot_say and notes: the schema has no place for them
    return c, bends


# ------------------------------------------------------------------ beats

def beats(card):
    """Every rhythm the card names, as the gene that can say it, grown and replayed."""
    nums, rows = card["numbers"], []
    named = [("beat_ticks", nums.get("beat_ticks"))]
    named += OTHER_BEATS.get(card["name"], [])
    for what, d in named:
        if not isinstance(d, int):
            rows.append(dict(what=what, ticks=None, gene="none", note="the body has no rhythm of its own"))
            continue
        row = dict(what=what, ticks=d)
        if 4 <= d <= 16 and d % 2 == 0:
            record, _, _ = pulse.variant(pulse.gene(f"Flash every {d} ticks"), "auto")
            row.update(gene="pulse", cells=record["winner"]["cells"], sign=record["winner"]["sign"],
                       replay=bool(record["winner"]["passed"]))
        else:
            g = vernier.gene(d)
            m = vernier.measure(vernier.descriptor(g), d)
            ok = vet(g, SCHEMA, "#VernierGene")
            row.update(gene="vernier", pitches=g["pitches"], entries=g["entries"], cells=sum(g["pitches"]),
                       replay=bool(m["passed"]), vet=None if ok is None else not ok,
                       why="odd" if d % 2 else "longer than 16 ticks" if d > 16 else "shorter than 4 ticks")
        rows.append(row)
    return rows


# ------------------------------------------------------------------ main

def main():
    loose = loosened_schema()
    table = []
    for name, card_name, page, title in CREATURES:
        card = json.loads((BODIES/f"{card_name}.body.json").read_text(encoding="utf-8"))
        hand = fish_hand() if name == "fish" else \
            json.loads((BODIES/f"{card_name}.hand.json").read_text(encoding="utf-8"))["lines"]
        known = set(L.FUNCTIONS) | set(design.EXTRA_FUNCTIONS) | set(gaits.FUNCTIONS)
        row = dict(name=name, title=title, page=page, card=f"autobrain/bodies/{card_name}.body.json",
                   sentence=card["sentence"], senses=len(card["senses"]), actions=len(card["actions"]),
                   needs=len(card["needs"]), hand_lines=len(hand),
                   numbers=sum(isinstance(v, (int, float)) for v in walk(card["numbers"])),
                   cannot_say=[dict(field=x["field"], kind=kind(x["field"]), true=str(x.get("true"))[:160])
                               for x in card.get("cannot_say", [])],
                   hand_verbs=sorted(Counter(h["does"] for h in hand).items()),
                   verbs_known=sum(h["does"] in known for h in hand),
                   lines=[dict(verb=h["does"], known=h["does"] in known, where=h["want"].split("/", 2)[2]) for h in hand])
        row["strict_vet"] = vet(card, SCHEMA)
        row["loose_vet"] = vet(card, loose)
        grown, stopped = grow(card)
        row["as_written"] = dict(stopped=stopped) if grown is None else compare(grown, hand)
        bent, bends = bend(card)
        row["bends"] = bends
        row["bent_vet"] = vet(bent, loose)
        grown_b, stopped_b = grow(bent)
        row["bent"] = dict(stopped=stopped_b) if grown_b is None else compare(grown_b, hand)
        row["beats"] = beats(card)
        table.append(row)
        genome = dict(format="creature-genome", version=1, name=name, written_by="claude:ox8z4o",
                      note="What this creature is born with, by reference: its body card (senses, actions, needs, "
                           "typed numbers) and its beats as genes. 'grows_back' says how much of the hand-wired "
                           "brain the designer regrows from the card today; 'cannot_say' is what the card format "
                           "has no word for. Generated by bestiary/grow.py; edit the card, not this file.",
                      body_card=row["card"],
                      hand_reference="volumes/ladder/twowant2.sheet.json" if name == "fish"
                      else f"autobrain/bodies/{card_name}.hand.json",
                      beats=row["beats"], grows_back=dict(hand_lines=len(hand), as_written=row["as_written"],
                                                          bent_into_schema=row["bent"], bends=len(bends)),
                      cannot_say=[x["field"] for x in row["cannot_say"]])
        if name == "pillbug":
            genome["lived_genome"] = "pillbug/genome.json"
        (HERE/"genomes").mkdir(exist_ok=True)
        (HERE/"genomes"/f"{name}.genome.json").write_text(json.dumps(genome, indent=1) + "\n", encoding="utf-8")
        a, b = row["as_written"], row["bent"]
        print(f"{name:9} hand {len(hand):2}  vet refuses {show(row['strict_vet'])}  as written "
              f"{a.get('exact', '-')}/{a.get('by_verb', '-')} ({a.get('stopped') or 'grew ' + str(a['grown'])})"[:150])
        print(f"{'':9} bent ({len(bends)} bends, vet {show(row['bent_vet'])}): exact {b.get('exact', '-')}, by verb "
              f"{b.get('by_verb', '-')}, extra {b.get('extra', '-')} {b.get('extra_verbs', b.get('stopped'))}; "
              f"verbs known {row['verbs_known']}/{len(hand)}; beats {[(x['ticks'], x['gene'], x.get('replay')) for x in row['beats']]}")
    (HERE/"results").mkdir(exist_ok=True)
    new = [r for r in table if r["name"] not in ("fish", "libbug", "pillbug")]
    kinds = Counter(x["kind"] for r in table for x in r["cannot_say"])
    hit = {k: sum(any(x["kind"] == k for x in r["cannot_say"]) for r in table) for k in kinds}
    totals = dict(new_creatures=len(new), hand_lines=sum(r["hand_lines"] for r in new),
                  exact_as_written=sum(r["as_written"].get("exact", 0) for r in new),
                  exact_bent=sum(r["bent"].get("exact", 0) for r in new),
                  by_verb_bent=sum(r["bent"].get("by_verb", 0) for r in new),
                  extra_bent=sum(r["bent"].get("extra", 0) for r in new),
                  bends=sum(len(r["bends"]) for r in new), verbs_known=sum(r["verbs_known"] for r in new),
                  cannot_say={k: dict(entries=n, creatures=hit[k]) for k, n in kinds.most_common()})
    print(json.dumps(totals))
    out = dict(totals=totals, format="bestiary-genomes", written_by="claude:ox8z4o", cue=bool(cue_bin()), creatures=table)
    (HERE/"results"/"table.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    (ROOT/"docs"/"bestiary"/"genomes.js").write_text(
        "// generated by bestiary/grow.py from bestiary/results/table.json; do not edit\n"
        "window.BESTIARY_GENOMES = " + json.dumps(out, separators=(",", ":")) + ";\n", encoding="utf-8")
    return 0


def walk(x):
    if isinstance(x, dict):
        for v in x.values():
            yield from walk(v)
    elif isinstance(x, list):
        for v in x:
            yield from walk(v)
    elif not isinstance(x, bool):
        yield x


def show(fields):
    return "not run" if fields is None else len(fields)


if __name__ == "__main__":
    sys.exit(main())

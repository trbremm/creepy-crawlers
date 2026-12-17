"""Experiment genomes: one file per old experiment or toy, in one dialect of the genome language.

Owner, 2026-12-17 01:34 CET: "That probably requires formalizing old experiments and toys with a new current
descriptor format that the whole project uses" / "A project genome? An experiment genome?" / "Turtles all the way!"

An experiment genome (genome/experiments/<name>.experiment.json) says what an old piece of work is in the words
the current method uses: its body card, its brain written as want lines (the hand reference), the cause chain
the designer reads backwards, who supplies each line in the running toy today (learned part, geometry, hand rule
or gap), whether each line grows back from the card, how to replay it and what it claimed. `parent` names the
experiment it came from, so the files form a tree whose root is the lab (turtles all the way up).

This file is the dialect's reader. It reads every word (the judge requires a reader per word), scores each
genome on the retrofit ladder and surveys which creature pages still have no genome at all.

    python genome/experiments.py               # ladder for every experiment genome + survey of creature pages
    python genome/experiments.py --check       # form only (runs in repo-checks through genome/check.py's C1/C2 too)
    python genome/experiments.py --replay NAME # run its replay command and compare the digest it records
    python genome/experiments.py --seed        # write genomes for the bestiary creatures (refuses to overwrite)
"""
import glob
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT/"genome"/"experiments"
FORMAT = "experiment-genome-v1"
SUPPLIERS = ("learned", "geometry", "hand", "gap")
GROWS = (None, "card", "card+causes", "card+hive-causes")
TOP = ("format", "name", "sentence", "parent", "body", "hand", "causes", "page", "code", "links", "replay",
       "claim", "route", "llm_off")
LINK = ("want", "supplier", "grows_from")

# The retrofit ladder. A rung is held only if every rung below it is held.
RUNGS = (
    ("described", "an experiment genome exists and passes form"),
    ("body", "its body card exists and the judge accepts it in the core words"),
    ("lines", "its brain is written as want lines (hand reference) with a supplier per line"),
    ("causes", "the card's cause chain (moved_by / keep) is written"),
    ("regrows", "at least half of the lines grow back from the card"),
    ("replays", "a replay command is recorded with the digest of what it wrote"),
    ("pandora", "a Pandora route grows and verifies it"),
    ("llm_off", "the live creature was run with every LLM disconnected"),
)


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def genomes():
    return {Path(f).name.split(".")[0]: load(f) for f in sorted(glob.glob(str(HERE/"*.experiment.json")))}


def form(g):
    """Problems with one genome's form. Every top word is read here."""
    bad = []
    for k in g:
        if k not in TOP:
            bad.append(f"'{k}' is not a word of the experiment-genome dialect")
    for k in ("format", "name", "sentence"):
        if not isinstance(g.get(k), str) or not g.get(k):
            bad.append(f"{k} must be a non-empty string")
    if g.get("format") != FORMAT:
        bad.append(f"format must be {FORMAT}")
    for k in ("body", "hand", "causes", "page"):
        v = g.get(k)
        if v is not None and not (ROOT/v).exists():
            bad.append(f"{k}: {v} does not exist")
    for p in g.get("code") or []:
        if not (ROOT/p).exists():
            bad.append(f"code: {p} does not exist")
    for i, link in enumerate(g.get("links") or []):
        for k in link:
            if k not in LINK:
                bad.append(f"links[{i}]: '{k}' is not a word")
        if link.get("supplier") not in SUPPLIERS:
            bad.append(f"links[{i}].supplier must be one of {SUPPLIERS}")
        if link.get("grows_from") not in GROWS:
            bad.append(f"links[{i}].grows_from must be one of {GROWS}")
    r = g.get("replay")
    if r is not None and not (isinstance(r.get("command"), list) and r.get("writes") and r.get("sha256")):
        bad.append("replay needs command (list), writes (path) and sha256")
    c = g.get("claim")
    if c is not None and not (isinstance(c.get("measure"), str) and isinstance(c.get("runs"), int)):
        bad.append("claim needs measure (text) and runs (int)")
    if g.get("llm_off") not in (None, True, False):
        bad.append("llm_off is true, false or null (not run)")
    if g.get("route") is not None:
        from pandora.routes import ROUTES
        if g["route"] not in ROUTES and g["route"] != "kraken":
            bad.append(f"route {g['route']} is not a Pandora route")
    return bad


def core_cards():
    return set(load(ROOT/"genome/words.json")["dialects"]["body-card"]["conform"])


def ladder(name, g, all_genomes=None):
    """Rungs held, the share of lines that grow back, and the first missing rung."""
    held = {}
    held["described"] = not form(g)
    card = Path(g["body"]).name.split(".")[0] if g.get("body") else None
    held["body"] = card is not None and card in core_cards()
    links = g.get("links") or []
    held["lines"] = bool(g.get("hand")) and bool(links)
    held["causes"] = bool(g.get("causes"))
    grown = sum(1 for link in links if link.get("grows_from"))
    held["regrows"] = bool(links) and grown * 2 >= len(links)
    held["replays"] = g.get("replay") is not None
    held["pandora"] = g.get("route") is not None
    held["llm_off"] = g.get("llm_off") is True
    rung = 0
    for key, _ in RUNGS:
        if not held[key]:
            break
        rung += 1
    parent = g.get("parent")
    if parent is not None and all_genomes is not None and parent not in all_genomes:
        held["described"] = False
    supply = {s: sum(1 for link in links if link.get("supplier") == s) for s in SUPPLIERS}
    return dict(name=name, rung=rung, next=RUNGS[rung][0] if rung < len(RUNGS) else None, held=held,
                lines=len(links), grown=grown, supply=supply, parent=parent)


def survey(gs):
    """Creature pages on the site and whether some experiment genome names them."""
    pages = load(ROOT/"docs/pages.json")["pages"]
    named = {g.get("page") for g in gs.values() if g.get("page")}
    out = []
    for p in pages:
        if p.get("level") != "creatures":
            continue
        path = "docs/" + p["path"]
        out.append(dict(page=path, title=p.get("title"), genome=any(n == path or n == path.rstrip("/") for n in named)))
    cards = sorted(Path(f).name.split(".")[0] for f in glob.glob(str(ROOT/"autobrain/bodies/*.body.json")))
    bodies = {Path(g["body"]).name.split(".")[0] for g in gs.values() if g.get("body")}
    return dict(pages=out, cards_without_genome=[c for c in cards if c not in bodies])


def sha(path):
    return hashlib.sha256((ROOT/path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def replay(name):
    g = genomes()[name]
    r = g["replay"]
    subprocess.run([sys.executable if c == "python" else c for c in r["command"]], cwd=ROOT, check=True,
                   capture_output=True)
    now = sha(r["writes"])
    return dict(name=name, writes=r["writes"], same=now == r["sha256"], sha256=now)


# ---------------------------------------------------------------- seeding from the bestiary (one time)
def supplier(by):
    text = " ".join(by or []).lower()
    if not text:
        return "gap"
    first = text.split(":")[0]
    if first.startswith(("part", "cell")) or " part " in text[:20]:
        return "learned"
    if first.startswith("geometry"):
        return "geometry"
    return "hand"


SEEDS = {
    "fly": ("The flying fruit fly: eyes, halteres and a wing hinge joined by five adders catch fruit in rooms.",
            "docs/fly/", ["fly/fly.py"]),
    "libbug": ("The critters library bug: a seek eye, a body wave and a relay walk it to food.",
               "docs/critters/", ["library/export_libbug.py"]),
    "pillbug": ("The pillbug walks to scent and rolls up when its budgets run low.", "docs/pillbug/",
                ["docs/pillbug/sim.mjs"]),
    "hopper": ("The grasshopper sways to measure a gap by parallax, then jumps.", "docs/hopper/", ["hopper/hopper.py"]),
    "spider": ("The web spinner lays an orb web from the hub outwards.", "docs/spider/", ["docs/spider/spider.js"]),
    "bolt": ("BOLT, the rolling ball, listens for knocks and remembers ways round.", "docs/bolt/",
             ["docs/bolt/recall/course.js"]),
    "biped": ("A human walker with arms on a stride clock restarted by touch.", "docs/biped/", ["biped/layers.py"]),
    "tentacle": ("One tentacle in a tank wall claims prey, reaches, mouths and eats.", "docs/tentacle/",
                 ["docs/tentacle/index.html"]),
}


def seed():
    HERE.mkdir(parents=True, exist_ok=True)
    regrow = load(ROOT/"autobrain/causal/results/regrow.json")
    rows = {r["name"]: r for r in regrow["creatures"]}
    written = []
    roots = {
        "lab": dict(format=FORMAT, name="lab", parent=None,
                    sentence="The lab: artificial organisms built to see how intelligence can arise (PRINCIPLES.md).",
                    page="docs/", code=["PRINCIPLES.md"], links=[], llm_off=None),
        "bestiary": dict(format=FORMAT, name="bestiary", parent="lab",
                         sentence="The bestiary written as genomes: nine body cards and hand brains, and how many "
                                  "hand lines the designer grows back (PR 378).",
                         page="docs/bestiary/genomes.html", code=["bestiary/grow.py"], links=[], llm_off=None),
        "causal-chain": dict(format=FORMAT, name="causal-chain", parent="bestiary",
                             sentence="The body read backwards: with moved_by and keep, 17 of 89 hand lines of six "
                                      "animals grow back, against 14 without the chain and 5 before (PR 393).",
                             page="docs/autobrain/chain.html", code=["autobrain/causal/regrow.py"], links=[],
                             replay=dict(command=["python", "autobrain/causal/regrow.py"],
                                         writes="autobrain/causal/results/regrow.json",
                                         sha256=sha("autobrain/causal/results/regrow.json")),
                             claim=dict(measure="hand lines grown back exactly, six animals", value=17, runs=1),
                             llm_off=None),
    }
    for name, (sentence, page, code) in SEEDS.items():
        hand = load(ROOT/f"autobrain/bodies/{name}.hand.json")["lines"]
        marks = [h["mark"] for h in rows[name]["hand"]] if name in rows else None
        if marks is None:              # the three animals the designer was written on: what the merged designer grows
            sys.path[:0] = [str(ROOT/"autobrain/causal"), str(ROOT/"autobrain"), str(ROOT/"bestiary")]
            import regrow as R
            card = load(ROOT/f"autobrain/bodies/{name}.body.json")
            base, _ = R.before_lines(card)
            m = R.match(base, hand, card)["marks"]
            rows[name] = dict(before=dict(marks=m))
            marks = m
        links = []
        for i, h in enumerate(hand):
            grows = None
            if marks is not None and marks[i] == 2:
                before = rows[name]["before"]["marks"][i] == 2
                grows = "card" if before else "card+causes"
            links.append(dict(want=h["want"], supplier=supplier(h.get("by")), grows_from=grows))
        causes = f"autobrain/causal/overlays/{name}.overlay.json"
        roots[name] = dict(format=FORMAT, name=name, parent="causal-chain" if (ROOT/causes).exists() else "bestiary",
                           sentence=sentence, body=f"autobrain/bodies/{name}.body.json",
                           hand=f"autobrain/bodies/{name}.hand.json",
                           causes=causes if (ROOT/causes).exists() else None, page=page, code=code, links=links,
                           llm_off=None)
    for name, g in roots.items():
        path = HERE/f"{name}.experiment.json"
        if path.exists():
            continue
        g = {k: g.get(k) for k in TOP if k in g}
        path.write_text(json.dumps(g, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        written.append(path.name)
    return written


def main(argv):
    sys.path.insert(0, str(ROOT))
    if "--seed" in argv:
        print(json.dumps(seed(), indent=1))
        return 0
    gs = genomes()
    if "--replay" in argv:
        print(json.dumps(replay(argv[argv.index("--replay") + 1]), indent=1))
        return 0
    bad = {n: form(g) for n, g in gs.items() if form(g)}
    for n, g in gs.items():
        if g.get("parent") is not None and g["parent"] not in gs:
            bad.setdefault(n, []).append(f"parent {g['parent']} has no experiment genome")
    if "--check" in argv:
        for n, b in bad.items():
            print(n, b)
        print("experiment genomes:", "ok" if not bad else "FAIL", len(gs))
        return 1 if bad else 0
    rows = [ladder(n, g, gs) for n, g in gs.items()]
    print("rungs: " + " ".join(f"{i+1}={k}" for i, (k, _) in enumerate(RUNGS)))
    print(f"{'genome':13} {'parent':13} rungs     lines grown  learned geometry hand gap")
    for r in rows:
        s = r["supply"]
        marks = "".join("#" if r["held"][k] else "." for k, _ in RUNGS)
        print(f"{r['name']:13} {str(r['parent']):13} {marks}  {r['lines']:5} "
              f"{r['grown']:5}  {s['learned']:7} {s['geometry']:8} {s['hand']:4} {s['gap']:3}")
    sv = survey(gs)
    have = sum(p["genome"] for p in sv["pages"])
    print(f"\ncreature pages with an experiment genome: {have} of {len(sv['pages'])}")
    print("body cards without one:", ", ".join(sv["cards_without_genome"]) or "none")
    tot = {k: sum(r["supply"][k] for r in rows) for k in SUPPLIERS}
    print("lines by supplier in the running toys:", tot, "| grow back:", sum(r["grown"] for r in rows),
          "of", sum(r["lines"] for r in rows))
    if bad:
        print("form problems:", bad)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

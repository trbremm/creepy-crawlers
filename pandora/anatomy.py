"""Developmental inventory. Descriptions only, no specialist imports or launch hooks."""

# id | display | area | supplier | ambition | input -> output | dependencies/cost | consumers | example | limits | files
_CARDS = """hive|Local Hive|living|Local Qwen|Plan and question a trial|Goal and measurements → plan or critique|Local Q8 weights, CPU inference|Grow and introspection|hive --help|Earlier reviewer prompts include supplied conclusions|hive.py
introspection|Introspection|living|Qwen and supplied retrieval|Recognise a missing ability|Observation → question, related memory and possible supplier|Hive, registry, up to 12 calls plus optional research|Needs|needs show 1|A cited field can still support a poor inference|introspection.py
needs|Needs|living|Supplied backlog, optional hive and typed search|Keep an unfinished ambition alive|Attempts → needs, help requests or a verified experimental indicator|SQLite, optional local inference and compiler|Chat, grow and hive|needs|Only the experimental indicator supports development|needs.py development.py
learn|Learn|living|Reviewed examples and supplied lookup|Remember corrections|Taught phrases → fallback routes for missed questions|Local phrase table, small CPU cost|Terminal chat, browser with routes, Monkeys|learn --help|Requires teaching or an explicitly loaded table|learn.py
catalog|Catalog|support|Supplied index|Find resources|Checkout paths → searchable entries|Git or directory scan|Chat, registry, Monkeys|list fly --kind script|Names can miss equivalent abilities|catalog.py
registry|Registry|support|Supplied contracts|Describe how operations connect|Operation name → sources, ports and limits|Catalog and board metadata|Hive, levels, discovery|port check computational|A source link does not prove execution|registry.py
language|Language|support|Supplied rules|Understand a request|Text → route or search fallback|Catalog and registry|Browser and terminal|ask How does Pandora work?|Finite phrase rules|language.py
interface|Pandora|support|Supplied interface|Let the owner direct the work|Local requests → chat, evidence and controls|CLI or loopback browser|Owner|--help|No automatic agent recruitment|__init__.py __main__.py server.py app.js index.html workbench.py workbench.css workbench.js
inventory|Anatomy|support|Supplied classifications|Separate contribution from availability|Module identity → role, limits and evidence|Static inventory and local audit|Registry, shelf and laboratory|audit|The audit uses selected cases|anatomy.py audit.py
einstein|Einstein|shelf|Designed geometry|Broaden search results|Ranked search hits → a first page spread across different folders|CPU when more than eight matches|Catalog search|ask find tree scripts|Variety of folders is a proxy for relevance|einstein.py
steampunk|SteamPunk|shelf|Supplied cache|Reduce repeated work|Repeated catalog queries → matches from a precomputed lowercase index|One session of extra RAM and setup|Opt-in chat and Monkeys|chat --help|Index is a snapshot|steampunk.py
freud|Freud|shelf|Supplied observer|Understand how a decision arose|Binary reviewer replay → recorded intermediate reads, logits and volume slots|Instrumented replay, local CPU|Levels and diagnostic viewers|freud check 010|No access to Qwen activations|freud.py
ego|Ego|shelf|Supplied cost rule|Spend effort selectively|Risk and cost of a missed error → decide whether to pay for a reference review|Small binary replay or user estimate|Diagnostic replay and Mirror transfer|ego check 011 3|Calibrated on eight scenes|ego.py
mirror|Mirror|shelf|Supplied prompts|Question the organisation of an operation|Operation and ports → draft review questions and missing links|Registry, local text|Levels and Ego|mirror notice|Drafts require interpretation|reflection.py
levels|Levels|shelf|Supplied joins and replay|Inspect the same operation across levels|Registered operation → six views, optional replay and volume comparison|Registry, optional volume CPU|Gestalt, Mirror, Spawn, Freud|levels check 010|Binary replay covers one check|levels.py difference.json
it|Project IT|shelf|Supplied inspection|Discover available resources|Local runtime → visible dependencies and optional compute checks|Local metadata, optional probe processes|Doctor and explicit runtime queries|it|Package presence does not establish performance|it.py
synthesis|Synthesis|shelf|Bounded program search|Construct a reusable operation|Input and output examples → executable Python expression from known operators|CPU search with a fixed budget|Project Monkeys|show pandora/synthesis.py|Examples can underdetermine the solution|synthesis.py
creature|Creature|shelf|Local model, genome and trained relay|Connect a nervous system to a body|Creature goal → physical interventions and motor path evidence|Qwen, Node, MuJoCo, NumPy|Grow and verify|grow --help|The supported body is the toddler. Motion alone cannot prove walking|creature.py colony.cjs
frankenbolt|Frankenbolt|shelf|Designed controller|Explore a rolling robot|Goal and position → preview or downloadable BOLT controller|Browser and volume compiler|BOLT lab|show pandora/bolt.py|Preview is illustrative. Hardware stays offline|bolt.py bolt.html bolt.js bolt-controller.mjs brain.mjs
drfrankenstein|DrFrankenstein|shelf|Volume compiler|Build reusable nervous systems|Volume definitions → runnable circuits and checked artifacts|Local compiler, optional native tools|Volumes, creature relay and BOLT|show volumes/BUILDER.md|Compilation does not establish behaviour|@volumes/BUILDER.md
supernova|Supernova|library|Research method|Keep useful evidence economically|Pascal results → selective evidence archive|Recorded inputs and local storage|Pascal archive experiment|show spawn/README.md|No ordinary cognition path established|@spawn/pascal_archive.py
singularity|Singularity|library|Research method|Reuse calculations across related observations|Pascal pulse inputs → shared row calculations|Pascal replay data|Pascal transport experiment|show spawn/README.md|This record covers the Pascal line only|@spawn/README.md
studies|Research notebooks|library|Experimental controls|Preserve surprises and alternatives|Fixtures → comparisons, traces and diagnostic studies|Varies by study|Laboratory|show pandora/README.md|Never count fixtures as live behaviour|needs_study.py ego_study.py steampunk_study.py rediscovery.py route.board routing_examples.json suggestion_examples.json"""


def inventory():
    rows = {}
    for line in _CARDS.splitlines():
        fields = line.split("|")
        row = dict(
            zip(
                (
                    "id",
                    "name",
                    "area",
                    "supplier",
                    "ambition",
                    "contract",
                    "cost",
                    "consumers",
                    "demo",
                    "limits",
                    "files",
                ),
                fields,
                strict=True,
            )
        )
        row["files"] = [
            p[1:] if p.startswith("@") else "pandora/" + p for p in row["files"].split()
        ]
        rows[row["id"]] = row
    return rows


AREAS = {
    "living": "Living organs",
    "support": "Infrastructure",
    "shelf": "The Shelf",
    "library": "Research library",
}
VIEWS = {
    "organs": ("living", "support"),
    "shelf": ("shelf",),
    "laboratory": ("library",),
    "audit": tuple(AREAS),
}
# CLI aliases and import paths point to the same entry. These are navigation, never task routing.
COMMANDS = {
    "grow": "creature",
    "verify": "creature",
    "ask": "language",
    "chat": "interface",
    "ui": "interface",
    "list": "catalog",
    "run": "interface",
    "show": "catalog",
    "brief": "catalog",
    "doctor": "it",
    "port": "registry",
    "coverage": "registry",
    "audit": "inventory",
    "organs": "inventory",
    "shelf": "inventory",
    "laboratory": "inventory",
}
EVIDENCE = "pandora/results/anatomy.json"


def owner_index(cards):
    index = {}
    for k, row in cards.items():
        for path in row["files"]:
            index[path] = k
        index["pandora." + k] = k
    for cmd, key in COMMANDS.items():
        index["pandora." + cmd] = key
    index["pandora"] = "interface"
    return index


def available(row, root):
    return all((root / p).is_file() for p in row["files"])


def snapshot():
    import json

    from .catalog import ROOT

    path = ROOT / EVIDENCE
    return json.loads(path.read_bytes()) if path.exists() else {}


def records(entries):
    if not hasattr(entries, "registry"):
        return []
    cards = entries.registry.cards
    results = snapshot()
    return [
        dict(
            row,
            available=available(row, entries.root),
            area_name=AREAS[row["area"]],
            evidence=results.get(k, {"verdict": "inconclusive", "test": "No saved comparison"}),
        )
        for k, row in cards.items()
    ]


def arguments(sub):
    for name in VIEWS:
        cmd = sub.add_parser(
            name,
            help={
                "organs": "live loop and infrastructure",
                "shelf": "working specialists",
                "laboratory": "experiments and diagnostic comparisons",
                "audit": "repeat local comparisons",
            }[name],
        )
        cmd.add_argument("component", nargs="?")
        cmd.add_argument("--json", action="store_true")
        if name == "audit":
            cmd.add_argument(
                "--body", action="store_true", help="also replay the saved local toddler trial"
            )


def command(entries, opts):
    import json

    rows = records(entries)
    if opts.action == "laboratory":
        # Include the measurements for the working modules as well as archived methods.
        rows.sort(key=lambda r: r["area"] != "library")
    else:
        rows = [r for r in rows if r["area"] in VIEWS[opts.action]]
    if opts.component:
        name = opts.component.casefold()
        rows = [r for r in rows if name in (r["id"], r["name"].casefold(), "pandora." + r["id"])]
        if not rows:
            raise ValueError("No matching component here. Try python -m pandora audit")
    if opts.action == "audit":
        from .audit import run

        results = run(entries, [r["id"] for r in rows], opts.body)
        for row in rows:
            row["evidence"] = results[row["id"]]
    if opts.json:
        print(json.dumps(rows, indent=2))
    else:
        for r in rows:
            test = r["evidence"]
            print(f"{r['name']} · {r['area_name']} · {test['verdict']}")
            print("  " + r["contract"])
            if opts.action == "audit" or opts.component:
                print("  " + r["supplier"] + " · " + test["test"])
            if opts.component:
                for key in ("ambition", "consumers", "cost", "limits"):
                    print("  " + key.title() + " · " + r[key])
                print("  python -m pandora " + r["demo"])
                print("  " + " · ".join(r["files"]))
                print(json.dumps(test, indent=2))
    return 0

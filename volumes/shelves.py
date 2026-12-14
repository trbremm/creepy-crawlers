"""DrFrankenstein's capability index. Read metadata without deserializing weights."""
import argparse
from collections import Counter
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PARTS = ROOT / "library/parts"
PAGE = ROOT / "docs/catalog/frankenstein/shelves.js"

# Index by the job recorded by the school. Architecture and status are separate axes.
SHELVES = {
    "computation": ("Comparison, routing & decoding", {
        "reader":"Accumulate bit agreement", "branch":"Select one of two bits",
        "raw":"Decode a byte and advance the scanner"}),
    "senses": ("Senses & perception", {
        "bearing":"Locate a light source", "range":"Estimate distance", "gap":"Find a gap by touch",
        "tentacle touch":"Sense contact along a tentacle", "tentacle touch_n16":"Sense contact on a 16-point ring"}),
    "reflexes": ("Reflexes & protection", {
        "antenna":"React to feeler contact", "antscan":"Steer from paired feelers",
        "keep":"Keep clear of a thread", "loom":"Slow down on approach",
        "startle (report any touch)":"Startle at a touch"}),
    "memory": ("Memory & time", {
        "bit":"Store one bit", "hold":"Hold a fading signal", "timer":"Track elapsed time",
        "habituation":"Adapt to repeated contact",
        "habituation schooled by consequences (twigs ~300 ticks, bite 6x startle)":"Learn from infrequent contact",
        "habituation schooled by consequences (twigs ~30 ticks, bite 6x startle)":"Learn from frequent contact"}),
    "drives": ("Effort & internal state", {
        "effort low-pass":"Smooth the effort signal", "twoway":"Accumulate increases and decreases"}),
    "decisions": ("Decisions & priorities", {
        "choose":"Select one location", "commit":"Maintain a side choice",
        "select":"Choose between fleeing and resting", "gate_flee":"Set the urge to flee",
        "gate_rest":"Set the urge to rest", "override":"Override a steering command",
        "compare":"Tell whether one level is above another"}),
    "navigation": ("Navigation & steering", {
        "seek":"Steer toward a cue","steer":"Convert a bearing to steering","gear":"Choose forward or reverse"}),
    "motion": ("Movement & coordination", {
        "leg":"Control a walking leg","fin":"Control a fin","tentacle bend":"Bend a tentacle",
        "follow":"Follow a neighbouring bend","bendcord":"Carry a bend along the body","body":"Propagate a body wave"}),
    "signals": ("Signal processing & wiring", {
        "rhythm":"Read pulse intervals and short-long alternation",
        "angle":"Encode steering as an angle","nangle":"Encode a number as an angle",
        "sum":"Add arrows","mult":"Multiply signals","norm":"Normalize an arrow",
        "invert":"Invert a travelling signal","relay":"Relay a signal"}),
}
STATUS = ("ready","experimental","held","missing")

# What a part is made of, a third axis beside job and status (owner, 2026-12-12).
# Only "volume" counts toward a claim that a creature is built from volumes.
MADE_OF = {
    "volume": "Trained point-cloud volume: local links in space, runs at other densities and sizes",
    "compiled": "A frozen volume flattened to a tensor schedule: the same part, faster and portable",
    "tensor": "Plain tensor network with no spatial layout (dense, attention, small MLP)",
    "language model": "Frozen language model context",
    "geometry": "Demonstrated geometric operation with no weights (field port, seam, adapter)",
    "hand rule": "Handwritten code behind a port: a scaffold queued for replacement",
    "undeclared": "Not declared and not derivable: fix the metadata",
}
# Part kinds written by the volume schools under library/parts.
VOLUME_KINDS = {"radial","cell","ring","chain","module","ring + link rule"}
LINKS = ("averaged","summed","not recorded")

# Entries outside library/parts. Each declares its type; boards are derived below.
OUTSIDE = (
    dict(id="bolt light place", made_of="tensor", shelf="memory",
         label="Recognize a survey endpoint or abstain", where="docs/bolt/light-place.js",
         note="Tied comparison and silence readouts, twelve lux samples"),
    dict(id="bolt light trust", made_of="tensor", shelf="memory",
         label="Accept a place and choose pose gains", where="docs/bolt/light-trust.js",
         note="Dense network on mean motion and light discrepancies"),
    dict(id="bolt shared light", made_of="tensor", shelf="memory",
         label="Predict a ninth light strip", where="docs/bolt/shared-read.js",
         note="Fixed grouping, tied cell and one learned scalar"),
    dict(id="bolt relative trail", made_of="tensor", shelf="memory",
         label="Score relative light and motion strips", where="docs/bolt/light-mood.js",
         note="Dense candidate scorer, separate from the hand scheduler in this file"),
    dict(id="bolt scripted mood", made_of="hand rule", shelf="decisions",
         label="Schedule light searches using scripted votes", where="docs/bolt/light-mood.js",
         note="Comparison arm with a sensor floor and travel veto"),
    dict(id="bolt learned mood", made_of="tensor", shelf="decisions",
         label="Allocate a search and admit its result", where="docs/bolt/mood-policy.js",
         note="Two dense networks on a fixed multiscale history readout"),
    dict(id="hive specialists", made_of="language model", shelf="agent",
         label="Answer a routed question (add, distance, maximum)", where="agent_shelf/routing/README.md",
         note="three frozen Qwen3 1.7B Q8 prompt contexts; replayed from saved replies"),
    dict(id="hive director", made_of="tensor", shelf="agent",
         label="Choose which specialist to ask", where="agent_shelf/routing/README.md",
         note="word presence, 8 tanh hidden units, 3 sigmoid outputs (frozen.npz, seeds 11, 29, 47)"),
    dict(id="field port", made_of="geometry", shelf="signals",
         label="Join parts through a labelled arrow on a slice ring", where="ribbon/fieldport.py",
         note="hand-made geometric port, accepted by the owner (PR 28)"),
)
BOARDS = ROOT / "volumes/boards"


def _density_module():
    """library/density_status.py (stdlib only): each part's density verdict (owner rule 12-08)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("density_status", ROOT / "library/density_status.py")
    module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    return module


def density(stem, meta, reg, module):
    st = module.status_for(stem, meta, reg)
    return None if st is None else {k: st[k] for k in ("verdict", "results", "seeds", "fix", "why_not_cloud") if st.get(k)}
ADAPTERS = {"copy","dip_x","dip_y"}  # geometric reshaping between port types, no weights


def classify(meta, weights_exist):
    if not weights_exist:
        return "missing"
    if meta.get("held"):
        return "held"
    return "ready" if meta.get("ready") is True else "experimental"


def made_of(meta):
    """Declared type wins; otherwise the school's kind says it is a volume."""
    declared = meta.get("made_of")
    if declared:
        if declared not in MADE_OF:
            raise ValueError(f"Unknown made_of {declared!r}; use one of {sorted(MADE_OF)}")
        return declared
    return "volume" if meta.get("kind") in VOLUME_KINDS else "undeclared"


def links(meta):
    """Whether the metadata records density-averaged links (owner rule, 12-08). Volumes only."""
    text = " ".join(str(meta.get(k) or "") for k in ("rule","runtime")).casefold()
    if "norm=false" in text:
        return "summed"
    if "averag" in text or "norm=true" in text or "fieldpart" in text:
        return "averaged"
    school = meta.get("school")
    if isinstance(school, dict) and school.get("avg") is True:   # library/reverse.py, antscan.py schools
        return "averaged"
    return "not recorded"


def hand_inputs(meta):
    """Inputs a school declared as handwritten scaffolds."""
    return sorted(k for k,v in (meta.get("scaffolds") or {}).items() if "(hand" in str(v))


def boards(folder=BOARDS):
    """Compiled boards: kernels are frozen shelf volumes, adapters are geometry."""
    out = []
    for path in sorted(folder.glob("*.json"), key=lambda p: p.name):
        b = json.loads(path.read_bytes())
        if not isinstance(b,dict) or "modules" not in b:
            continue
        kernels = b["parts"] if "parts" in b else {b["part"]["kernel"]:b["part"]}
        count = Counter()
        for module in b["modules"].values():
            for node in module["nodes"].values():
                op = node["op"]
                count["compiled" if op in kernels else "geometry" if op in ADAPTERS else "undeclared"] += 1
        out.append(dict(id=path.stem, made_of="compiled", where="volumes/boards/"+path.name,
                        kernels=sorted(kernels), nodes=dict(sorted(count.items())),
                        volume_share=f"{count['compiled']} of {sum(count.values())}"))
    return out


def inventory(folder=PARTS):
    index = {job:(key,label) for key,(_,jobs) in SHELVES.items() for job,label in jobs.items()}
    if len(index)!=sum(len(jobs) for _,jobs in SHELVES.values()):
        raise ValueError("A job appears on multiple shelves")
    names = {key:title for key,(title,_) in SHELVES.items()}
    entries = []
    dm = _density_module(); reg = dm.registry()
    for path in sorted(folder.glob("*.json"), key=lambda p: p.name):  # same order on Windows and Linux
        m = json.loads(path.read_bytes())
        job = m.get("job") or "unknown"
        shelf,label = index.get(job,("unassigned",job))
        names.setdefault(shelf,"Needs classification")
        weights = path.with_suffix(".pt")
        entries.append(dict(id=path.stem, declared=m.get("name"), job=job, label=label, shelf=shelf,
                            status=classify(m,weights.is_file()), made_of=made_of(m),
                            links=links(m) if made_of(m)=="volume" else None, hand_inputs=hand_inputs(m), kind=m.get("kind"), field=bool(m.get("field")),
                            seed=m.get("seed"), port=m.get("port"), bar=m.get("bar"),
                            held=m.get("held"), density=density(path.stem, m, reg, dm), metadata="library/parts/"+path.name,
                            weights="library/parts/"+weights.name if weights.is_file() else None))
    if not entries:
        raise ValueError(f"No part metadata in {folder}")
    return dict(version=2,shelves=names,made_of=MADE_OF,parts=entries,
                outside=[dict(o) for o in OUTSIDE],boards=boards() if folder==PARTS else [])


def select(data,shelf=None,status=None,job=None,query="",require_port=False,material=None):
    for r in data["parts"]:
        if shelf and r["shelf"]!=shelf or status and r["status"]!=status or job and r["job"]!=job:
            continue
        if material and r["made_of"]!=material:
            continue
        if require_port and not r["port"]:
            continue
        if query.casefold() in " ".join(str(r[k]) for k in ("id","label","job","kind","made_of","port")).casefold():
            yield r


def javascript(data):
    return "const FRANKENSTEIN = "+json.dumps(data,ensure_ascii=True,allow_nan=False,indent=1)+";\n"


def main():
    data = inventory()
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--shelf",choices=data["shelves"])
    cli.add_argument("--status",choices=STATUS)
    cli.add_argument("--job")
    cli.add_argument("--find",default="")
    cli.add_argument("--made-of",choices=MADE_OF,help="What the part is made of")
    cli.add_argument("--require-port",action="store_true")
    cli.add_argument("--json",action="store_true")
    cli.add_argument("--build",action="store_true",help="Refresh the complete offline catalog")
    args = cli.parse_args()
    if args.build:
        PAGE.write_text(javascript(data),encoding="utf-8",newline="\n")
    rows = list(select(data,args.shelf,args.status,args.job,args.find,args.require_port,args.made_of))
    if args.json:
        print(json.dumps({**data,"parts":rows},ensure_ascii=True,allow_nan=False))
    elif args.job or args.shelf or args.find or args.made_of:
        for r in rows:
            print(f"{r['id']:34} {r['status']:13} {r['made_of']:8} {r['links']:10} {(r['density'] or {}).get('verdict','no density line'):14} {r['label']}")
    else:
        print(f"{'shelf':16} {'total':>6}",*(f"{s:>13}" for s in STATUS))
        for key in data["shelves"]:
            counts = Counter(r["status"] for r in rows if r["shelf"]==key)
            print(f"{key:16} {sum(counts.values()):6}",*(f"{counts[s]:13}" for s in STATUS))
        made = Counter(r["made_of"] for r in rows); link = Counter(r["links"] for r in rows if r["made_of"]=="volume")
        print("\nmade of:", ", ".join(f"{k} {v}" for k,v in made.items()),
              "| volume links:", ", ".join(f"{k} {link[k]}" for k in LINKS))
        print("leaning on hand rules:", sum(bool(r["hand_inputs"]) for r in rows))
        for o in data["outside"]:
            print(f"outside: {o['id']:18} {o['made_of']:15} {o['label']}")
        for b in data["boards"]:
            print(f"board:   {b['id']:18} compiled         volume nodes {b['volume_share']}  {b['nodes']}")


if __name__=="__main__":
    main()

"""DrFrankenstein's capability index. Read metadata without deserializing weights."""
import argparse
from collections import Counter
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PARTS = ROOT / "library/parts"
PAGE = ROOT / "docs/catalog/frankenstein/shelves.js"


def made_of(meta):
    kinds = {"radial","cell","ring","chain","module","ring + link rule"}
    return meta.get("made_of") or ("volume" if meta.get("kind") in kinds else "undeclared")


def links(meta):
    """Same density classification as the language ladder at 8f3d5b05."""
    text = " ".join(str(meta.get(k) or "") for k in ("rule", "runtime")).casefold()
    if "norm=false" in text:
        return "summed"
    if "averag" in text or "norm=true" in text or "fieldpart" in text:
        return "averaged"
    school = meta.get("school")
    if isinstance(school, dict) and school.get("avg") is True:
        return "averaged"
    return "not recorded"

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
        "gate_rest":"Set the urge to rest", "override":"Override a steering command"}),
    "navigation": ("Navigation & steering", {
        "seek":"Steer toward a cue","steer":"Convert a bearing to steering","gear":"Choose forward or reverse"}),
    "motion": ("Movement & coordination", {
        "leg":"Control a walking leg","fin":"Control a fin","tentacle bend":"Bend a tentacle",
        "follow":"Follow a neighbouring bend","bendcord":"Carry a bend along the body","body":"Propagate a body wave"}),
    "signals": ("Signal processing & wiring", {
        "angle":"Encode steering as an angle","nangle":"Encode a number as an angle",
        "sum":"Add arrows","mult":"Multiply signals","norm":"Normalize an arrow",
        "invert":"Invert a travelling signal","relay":"Relay a signal"}),
}
STATUS = ("ready","experimental","held","missing")


def classify(meta, weights_exist):
    if not weights_exist:
        return "missing"
    if meta.get("held"):
        return "held"
    return "ready" if meta.get("ready") is True else "experimental"


def inventory(folder=PARTS):
    index = {job:(key,label) for key,(_,jobs) in SHELVES.items() for job,label in jobs.items()}
    if len(index)!=sum(len(jobs) for _,jobs in SHELVES.values()):
        raise ValueError("A job appears on multiple shelves")
    names = {key:title for key,(title,_) in SHELVES.items()}
    entries = []
    for path in sorted(folder.glob("*.json")):
        m = json.loads(path.read_bytes())
        job = m.get("job") or "unknown"
        shelf,label = index.get(job,("unassigned",job))
        names.setdefault(shelf,"Needs classification")
        weights = path.with_suffix(".pt")
        entries.append(dict(id=path.stem, declared=m.get("name"), job=job, label=label, shelf=shelf,
                            status=classify(m,weights.is_file()), kind=m.get("kind"), field=bool(m.get("field")),
                            seed=m.get("seed"), port=m.get("port"), bar=m.get("bar"),
                            held=m.get("held"), metadata="library/parts/"+path.name,
                            weights="library/parts/"+weights.name if weights.is_file() else None))
    if not entries:
        raise ValueError(f"No part metadata in {folder}")
    return dict(version=1,shelves=names,parts=entries)


def select(data,shelf=None,status=None,job=None,query="",require_port=False):
    for r in data["parts"]:
        if shelf and r["shelf"]!=shelf or status and r["status"]!=status or job and r["job"]!=job:
            continue
        if require_port and not r["port"]:
            continue
        if query.casefold() in " ".join(str(r[k]) for k in ("id","label","job","kind","port")).casefold():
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
    cli.add_argument("--require-port",action="store_true")
    cli.add_argument("--json",action="store_true")
    cli.add_argument("--build",action="store_true",help="Refresh the complete offline catalog")
    args = cli.parse_args()
    if args.build:
        PAGE.write_text(javascript(data),encoding="utf-8",newline="\n")
    rows = list(select(data,args.shelf,args.status,args.job,args.find,args.require_port))
    if args.json:
        print(json.dumps({**data,"parts":rows},ensure_ascii=True,allow_nan=False))
    elif args.job or args.shelf or args.find:
        for r in rows:
            print(f"{r['id']:34} {r['status']:13} {r['label']}")
    else:
        print(f"{'shelf':16} {'total':>6}",*(f"{s:>13}" for s in STATUS))
        for key in data["shelves"]:
            counts = Counter(r["status"] for r in rows if r["shelf"]==key)
            print(f"{key:16} {sum(counts.values()):6}",*(f"{counts[s]:13}" for s in STATUS))


if __name__=="__main__":
    main()

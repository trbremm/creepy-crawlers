"""Read-only review of experiment genomes and declared Pandora recipes."""
from collections import Counter
import json
from pathlib import Path

from mendel.experiment import ROOT, load, string, validate
from pandora.catalog import catalog
from .discovery import discover

PROMPTS = {
    "title": "What is this study called?",
    "question": "What question should the experiment settle?",
    "prediction": "What do you expect, and what would disprove it?",
    "mechanism": "Which relationships are supplied, developed or learned?",
    "parts": "Which parts supply the mechanism?",
    "try": "What single intervention changes the next result?",
    "observe": "What must the next reader recover, and when?",
    "control": "Which cut or address swap separates two explanations?",
    "procedure": "How can someone replay the same starting state and seeds?",
    "limits": "What remains supplied, untested or confounded?",
    "sources": "Where are the notebook, code and evidence?",
    "claims": "Which observations, results and scopes were recorded?",
    "status": "How strong is the evidence?",
}


def populated(x):
    return string(x) and x.strip().casefold() not in {"?", "todo", "tbd", "..."}


def describe(g, path, root):
    gaps = {}
    for key, prompt in PROMPTS.items():
        v = g.get(key)
        if key in ("parts", "claims", "sources"):
            ok = isinstance(v, list) and v and all(
                (isinstance(row,list) and len(row)==3 and all(map(populated,row)))
                if key == "claims" else populated(row) for row in v)
        else:
            ok = populated(v)
        if not ok:
            gaps[key] = prompt
    try:
        # A draft can be valid to save while still incomplete for reuse.
        validate(g, path.stem, root)
        validate(dict(g, phase="ship"), path.stem, root)
        if g["phase"] == "ship":
            for key in g["related"]:
                other = (path.parent / (key+".json")).resolve()
                if not other.is_relative_to(root) or not other.is_file():
                    gaps["related"] = f"Where is the related study {key}?"
                    break
                record = load(other)
                if not isinstance(record,dict) or record.get("id") != key or record.get("phase") != "ship":
                    gaps["related"] = f"Is {key} a shipped study?"
                    break
    except (ValueError, TypeError, OSError, RuntimeError) as exc:
        gaps["schema"] = f"Can you repair the experiment definition ({exc})?"
    return gaps


def receiver(root, sources, spec):
    if spec is None:
        return dict(status="unmapped", question="Which recorded inputs, intervention and outcome can test what the reader recovers?")
    try:
        if set(spec) not in ({"source","keep","restore","target"},
                             {"source","rows","keep","restore","target"}):
            raise ValueError("expected source, keep, restore, target and optional rows")
        source = spec["source"]
        if not string(source) or source not in sources or Path(source).is_absolute() or ".." in Path(source).parts:
            raise ValueError("cite the evidence in sources")
        path = (root/source).resolve()
        if not path.is_relative_to(root) or path.suffix != ".json" or path.stat().st_size > 4000000:
            raise ValueError("expected local JSON up to 4 MB")
        data = load(path)
        if not isinstance(data,list):
            raise ValueError("expected an array of observations")
        rows = []
        for obj in data:
            group = obj[spec["rows"]] if "rows" in spec else [obj]
            if not isinstance(group,list) or len(rows)+len(group)>256:
                raise ValueError("use up to 256 observations")
            rows.extend(group)
        kept, extra, target = spec["keep"],spec["restore"],spec["target"]
        if not isinstance(kept,list):
            raise ValueError("keep must be a list")
        keys = [*kept,extra,target]
        if not all(map(populated,keys)) or len(set(keys)) != len(keys):
            raise ValueError("use independent fields")
        for key in keys:
            types = {type(r[key]) for r in rows}
            if len(types)!=1 or not types <= {str,int,float,bool}:
                raise ValueError(f"expected homogeneous scalar values for {key}")
            for row in rows:
                json.dumps(row[key],allow_nan=False)
        from pandora.recursive_lab import challenge
        test = challenge(rows, kept, extra, target)
        coarse, fine = test["coarse"],test["refined"]
        result = dict(source=source,coarse=coarse,refined=fine,target=target)
        if coarse["lost"]:
            i,j = coarse["lost"][0]
            result["witness"] = [{k:rows[x][k] for k in keys} for x in (i,j)]
        if fine["lost"]:
            return dict(result,status="conflict",question="Which missing distinction still changes the outcome?")
        counts = Counter(tuple(r[k] for k in fine["keys"]) for r in rows)
        untested = [i for i in sorted({i for pair in coarse["lost"] for i in pair})
                    if counts[tuple(rows[i][k] for k in fine["keys"])] < 2]
        if untested:
            result["unrepeated"] = untested
        if not fine["pairs"] or untested:
            return dict(result,status="untested",question="Can you repeat a condition after restoring the field?")
        return dict(result,status="separated" if coarse["lost"] else "no observed conflict")
    except (KeyError,ValueError,TypeError,OSError,RuntimeError) as exc:
        return dict(status="invalid",question=f"Can you repair the reader comparison ({exc})?")


class Shelf:
    """A recipe names a registered implementation and typed child requirements."""
    def __init__(self, entries, book):
        self.entries = entries
        self.registry = entries.registry
        if (not isinstance(book,dict) or set(book)!={"version","recipes","studies"}
                or type(book["version"]) is not int or book["version"]!=1
                or not all(isinstance(book[k],dict) for k in ("recipes","studies"))):
            raise ValueError("Expected an Insight v1 shelf with recipes and studies")
        self.recipes = book["recipes"]
        self.studies = book["studies"]
        self.hints = {}

    def suggest(self, name):
        if name not in self.hints:
            words = name.casefold().replace("-"," ").replace("_"," ").split()
            # A lexical match is a lead only. Never promote it to a supplier.
            self.hints[name] = sorted((op for op,e in self.entries.items()
                if e.kind in ("script","module","tool")
                and all(w in op.casefold() for w in words)),key=lambda s:(len(s),s))[:3]
        return self.hints[name]

    def plan(self, parts, bindings):
        gaps, order, done = [],[],{}
        def ask(chain, question, candidates=None, *, unbound=False):
            gaps.append(dict(path=chain,question=question,candidates=candidates or [],unbound=unbound))
            return False

        def visit(name, expected, chain):
            path = chain+[name]
            if name in chain[1:]:
                return ask(path,"Which dependency breaks this cycle?")
            if len(path)>33 or len(done)+len(chain)>512:
                return ask(path,"Can you split this plan into smaller recipes?")
            recipe = self.recipes.get(name)
            if not isinstance(recipe,dict):
                return ask(path,"Which recipe provides this operation?",self.suggest(name))
            if (set(recipe)!={"operation","provides","requires"} or
                    not populated(recipe["operation"]) or not populated(recipe["provides"])
                    or not isinstance(recipe["requires"],dict)):
                return ask(path,"Can you name the operation, what it provides and what it requires?")
            if recipe["provides"] != expected:
                return ask(path,f"Who converts {recipe['provides']} to {expected}?")
            if name in done:
                return done[name]
            op = recipe["operation"]
            ok = True
            try:
                entry = self.registry.record(op)
                port = entry["ports"]["computational"]
                if port["status"]!="mapped" or not entry["argv"]:
                    raise ValueError("no computational supplier")
                source = port["source"]
                if (not isinstance(source,str) or source not in self.entries or
                        self.entries[source].kind not in ("script","module","tool")):
                    raise ValueError("expected a registered implementation")
                file = (self.entries.root/source).resolve()
                if not file.is_relative_to(self.entries.root) or not file.is_file() or file.stat().st_size==0:
                    raise ValueError("missing implementation")
            except (ValueError,OSError,RuntimeError):
                ok = ask(path,f"Which Pandora implementation supplies {op}?",self.suggest(op))
            for child, contract in recipe["requires"].items():
                if not populated(child) or not populated(contract):
                    ok = ask(path,"Which child output does this step require?")
                elif not visit(child,contract,path):
                    ok = False
            done[name] = ok
            if ok:
                order.append(dict(recipe=name,operation=entry["operation"],source=source,
                                  provides=expected,requires=recipe["requires"]))
            return ok

        if not isinstance(bindings,dict):
            ask([],"Can you map each named part to a recipe?")
            bindings = {}
        for part in dict.fromkeys(parts):
            binding = bindings.get(part)
            if (not isinstance(binding,list) or len(binding)!=2 or not all(map(populated,binding))):
                ask([part],"Which recipe and output supply this part?",self.suggest(part),unbound=True)
            else:
                visit(*binding,[part])
        for extra in sorted(set(bindings)-set(parts)):
            ask([extra],"Does this binding still belong to the experiment?")
        status = "unmapped" if not bindings else "blocked" if gaps else "mapped"
        return dict(status=status,order=order,gaps=gaps)


def scan(root=ROOT, target="experiments", shelf="insight/shelf.json", *, base_only=False):
    root = Path(root).resolve()
    location = (root/target).resolve()
    book = (root/shelf).resolve()
    if not location.is_relative_to(root) or not book.is_relative_to(root):
        raise ValueError("Choose paths inside the checkout")
    paths = [location] if location.is_file() else sorted(
        p for p in location.rglob("*.json")
        if not p.is_relative_to(root/"experiments/site") and p.is_file())
    if not paths:
        raise ValueError("No experiment definitions found")
    contents = load(book)
    grown = root/"insight/grown.json"
    if not base_only and book == root/"insight/shelf.json" and grown.is_file():
        from .growth import combine
        contents = combine(root, contents, load(grown))
    knowledge = Shelf(catalog(root),contents)
    studies = []
    cache = {}
    ids = Counter(p.stem for p in paths)
    for path in paths:
        row = dict(path=path.relative_to(root).as_posix(),id=path.stem)
        studies.append(row)
        try:
            if not path.resolve().is_relative_to(root) or path.suffix!=".json":
                raise ValueError("expected local experiment JSON")
            g = load(path)
            if not isinstance(g,dict):
                raise ValueError("expected an object")
        except (ValueError,RuntimeError,OSError) as exc:
            row.update(description={"file":f"Can you repair the file ({exc})?"},
                       reuse=dict(status="blocked",order=[],gaps=[]),reader=dict(status="unmapped"))
            continue
        gaps = describe(g,path,root)
        study = knowledge.studies.get(path.stem,{})
        if ids[path.stem]>1 or g.get("id")!=path.stem:
            gaps["id"] = "Which unique filename and ID identify this study?"
            study = {}
        if not isinstance(study,dict) or set(study)-{"parts","reader"}:
            gaps["binding"] = "Which parts and reader belong in the study binding?"
            study = {}
        parts = g.get("parts")
        parts = [p for p in parts if populated(p)] if isinstance(parts,list) else []
        plan = knowledge.plan(parts,study.get("parts",{}))
        if "parts" in gaps:
            plan["status"] = "blocked"
        sources = g.get("sources")
        read = receiver(root,sources if isinstance(sources,list) else [],study.get("reader"))
        hints = discover(sources if isinstance(sources,list) else [],knowledge.entries,cache)
        phase = g.get("phase") if string(g.get("phase")) else "unknown"
        row.update(phase=phase,description=gaps,reuse=plan,reader=read,hints=hints)
    for item in studies:
        item["review"] = bool(item["description"] or item["reuse"]["status"]!="mapped"
                              or "question" in item["reader"] or item["reader"]["status"]=="unmapped")
    seen = Counter(op["recipe"] for study in studies for op in study["reuse"]["order"])
    cited = Counter(k for study in studies for k in study.get("hints",{}).get("imports",{}))
    missing = Counter(gap["path"][0] for study in studies for gap in study["reuse"]["gaps"]
                      if gap["unbound"])
    return dict(recurring_parts={k:n for k,n in sorted(missing.items()) if n>1},
                shared_recipes={k:n for k,n in sorted(seen.items()) if n>1},
                shared_sources={k:n for k,n in sorted(cited.items()) if n>1},
                total=len(studies),described=sum(not s["description"] for s in studies),
                mapped=sum(s["reuse"]["status"]=="mapped" for s in studies),
                review=sum(s["review"] for s in studies),studies=studies)


def arguments(parser):
    parser.add_argument("target",nargs="?",default="experiments",help="experiment file or directory under the checkout")
    parser.add_argument("--shelf",default="insight/shelf.json")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--grow", action="store_true", help="build, test and save derived recipes")
    mode.add_argument("--verify", action="store_true", help="rebuild and compare without writing")
    mode.add_argument("--questions", action="store_true", help="choose the next measurement before revealing answers, add --details to run the trials")
    mode.add_argument("--primitives", action="store_true", help="rediscover clock and heading operations without writing")
    mode.add_argument("--base", action="store_true", help="disable derived recipes")
    parser.add_argument("--json",action="store_true",help="print machine-readable findings")
    parser.add_argument("--check",action="store_true",help="exit 1 for any open review question")
    parser.add_argument("--details",action="store_true",help="show questions, suggestions and dependency order")


def command(opts):
    growth = None
    if opts.questions:
        from .questions import command as questions_command
        return questions_command(opts)
    if opts.primitives:
        if opts.target != "experiments" or opts.shelf != "insight/shelf.json" or opts.check:
            raise ValueError("Primitive discovery uses fixed fixtures without audit options")
        from .transfer import rebuild
        from .growth import BASE
        result = rebuild(load(BASE), catalog(ROOT))
        evidence = result["discovery"]
        if opts.json:
            print(json.dumps(result, indent=2, allow_nan=False))
        else:
            print("Clock alone left", len(evidence["clock"]["survivors"]), "candidates")
            for step in evidence["route"]["steps"]:
                chosen = step["plan"]["selected"]
                print("Asked", chosen["study"], chosen["port"], chosen["index"], "remaining", step["left"])
            print("With spring observations", evidence["joint"]["survivors"])
            print("Without inheritance", evidence["without_parent"])
            for name, trial in result["trials"].items():
                print(name, trial["control"])
        return 0
    if opts.grow or opts.verify:
        if opts.target != "experiments" or opts.shelf != "insight/shelf.json":
            raise ValueError("Growth and replay use the full local corpus and default shelf")
        from .growth import run
        growth = run(opts.verify)
    report = scan(ROOT,opts.target,opts.shelf,base_only=opts.base)
    if growth:
        report["growth"] = growth
        if not opts.json:
            print("Insight", growth["action"], growth["recipes"], "derived recipes for",
                  len(growth["studies"]), "studies")
            for goal, proof in growth["proofs"].items():
                print(" ", goal, proof["hive"]["examples"], proof["control"])
    if opts.json:
        print(json.dumps(report,indent=2,allow_nan=False))
    else:
        print("Insight | {total} scanned, {described} with complete fields, {mapped} mapped, {review} awaiting review".format(**report))
        if report["shared_recipes"]:
            print("Reused recipes:", ", ".join(report["shared_recipes"]))
        if report["recurring_parts"]:
            print("Repeated names to bind:", ", ".join(f"{p} ({n})" for p,n in report["recurring_parts"].items()))
        if report["shared_sources"]:
            top = Counter(report["shared_sources"]).most_common(5)
            print("Common source candidates:", ", ".join(f"{p} ({n})" for p,n in top))
        print("Static review only. No experiments run. Use --details for questions.")
        for row in report["studies"]:
            plan, read = row["reuse"],row["reader"]
            print(f"{row['id']}  |  {len(row['description'])} description gaps  |  "
                  f"{plan['status']} ({len(plan['gaps'])} gaps)  |  reader {read['status']}")
            if opts.details or report["total"]==1:
                for k,v in row["description"].items():
                    print(f"  {k}  {v}")
                hints = row.get("hints",{})
                if hints.get("cited"):
                    print("  Cited scripts (unverified):", ", ".join(hints["cited"]))
                    for script, imports in hints["imports"].items():
                        if imports and script in hints["cited"] and not plan["order"]:
                            print("    ",script,"->",", ".join(imports))
                    if hints["skipped"] or hints["truncated"]:
                        print("    Partial import graph. See --json.")
                for item in plan["order"]:
                    print(f"  + {item['recipe']}  {item['source']} -> {item['provides']}")
                for gap in plan["gaps"]:
                    print("  ?"," > ".join(gap["path"]),gap["question"])
                    if gap["candidates"]:
                        print("    Possible matches only:",", ".join(gap["candidates"]))
                if "coarse" in read:
                    for key in ("coarse","refined"):
                        comparison = read[key]
                        print("  Reader", "+".join(comparison["keys"]), "->", read["target"],
                              f"  {len(comparison['lost'])} conflicts in {comparison['pairs']} comparisons")
                if "witness" in read:
                    print("  Opposing observations:",json.dumps(read["witness"]))
                if "question" in read:
                    print("  ?", read["question"])
    return int(opts.check and report["review"]>0)

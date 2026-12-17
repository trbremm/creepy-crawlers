"""Offline picture-word school and independent card rubric."""
import argparse
import json
import re
from pathlib import Path
from escher.pictures import print_set, plate, svg
from escher.words import LEX, PENS, WORDS, lessons, read
from mendel import escher
from .escher_school import ROOT, GOAL, SEEDS, dump, offline

CORRECTION = "I meant illustrations like the ones on the experiment cards on the website, not graphs. Can we teach Escher to draw what the experiment is about?"
RUBRIC = """
fly/ fly fruit chase
fly/rhythm.html fly lamps listen
pillbug/ pillbug shelter roll
spider/ spider web spin
tentacle/ arm ball curl
kraken/ kraken skip tug
water/ fish pond swim
bodygen/ fish mirror skip
joint/ fish paper skip
hopper/ hopper skip leap
antennae/ bug logs sweep
critters/ bug pit avoid
reverse/ bug skip retreat
bend/ bug skip bend
biped/ walker skip push
bolt/ sphere skip roll
frankenbolt/ sphere beacon listen
frankenbolt/rooms.html sphere lamp glow
bolt/taps.html sphere thumper chase
chatter/ pair skip call
"""
# Paired prompts never used in practice.
FLIPS = [
    ("fly fruit", "bug fruit", "fly fruit skip", "bug fruit skip"),
    ("fly fruit", "fly lamp", "fly fruit skip", "fly lamp skip"),
    ("fly fruit follows", "fly fruit backwards", "fly fruit chase", "fly fruit retreat"),
    ("bug shelter follows", "bug shelter backwards", "bug shelter chase", "bug shelter retreat"),
]


def pages(registry=None):
    """Keep the original dd2dbc67 exam separate from evolving site copy."""
    if registry is None:
        texts = json.loads((ROOT/"escher/scene_inputs.json").read_bytes())
    else:
        data = json.loads(Path(registry).read_bytes())
        texts = {r["path"]:r.get("title","")+" "+r.get("blurb","") for r in data["pages"]}
    return [(path,texts[path],goal) for path,goal in
            (line.split(" ",1) for line in RUBRIC.strip().splitlines())]


def names(plan):
    return " ".join(bank[n] if n < len(bank) else "unknown" for bank,n in zip(PENS,plan,strict=True))


def dictionary(text):
    """Explicit comparison only. Never called by the worker or the drawing command."""
    tokens = re.findall("[a-z]+",text.lower())
    return " ".join(next((LEX[w] for w in tokens if LEX.get(w) in pens[1:]),"skip")
                    for pens in PENS)


def build(out, registry=None):
    out.mkdir(exist_ok=True,parents=True)
    records = pages(registry)
    texts = [t for _,t,_ in records]+[text for f in FLIPS for text in f[:2]]
    goals = [g for _,_,g in records]+[g for f in FLIPS for g in f[2:]]
    inputs = list(map(read,texts))
    report = dict(goal=GOAL+[CORRECTION],words=WORDS, exams=list(zip(texts,goals)),
                  dictionary=[dictionary(t) for t in texts], runs=[])
    for seed in SEEDS:
        gene = escher.scenes(seed)
        board = escher.grow(gene)
        lesson = lessons(seed)
        half = len(lesson)//2
        job = dict(lessons=lesson,scenes=inputs)
        full, frozen, mid = offline(board,[job,dict(job,freeze=True),dict(lessons=lesson[:half])])
        path = out/f"{seed}.json"
        dump(path,dict(gene=gene,state=full["state"]))
        saved = json.loads(path.read_bytes())
        exam = dict(saved=saved["state"],scenes=inputs)
        again, broken, resumed = offline(escher.grow(saved["gene"]),[
            exam,dict(exam,cut=dict(split=True)),dict(saved=mid["state"],lessons=lesson[half:],scenes=inputs)])
        assert again["state"] == resumed["state"] == full["state"]
        assert again["plans"] == resumed["plans"] == full["plans"]
        assert mid["choices"]+resumed["choices"] == full["choices"]
        def grade(plans):
            return sum(a==b for a,b in zip(plans[:20],goals[:20],strict=True))
        plans = list(map(names,again["plans"]))
        report["runs"].append(dict(seed=seed,plans=plans,correct=grade(plans),
            frozen=grade(list(map(names,frozen["plans"]))),split=grade(list(map(names,broken["plans"]))),
            constant=max(grade([g]*20) for g in goals[:20]),
            flips=sum(plans[i:i+2]==goals[i:i+2] for i in range(20,len(goals),2)),restart=True))
    print_set(out,report["runs"][0]["plans"])
    dump(out/"report.json",report)
    return report


def draw(text,out,file):
    saved = json.loads((out/"11.json").read_bytes())
    if saved["gene"] != escher.scenes(11):
        raise ValueError("Wrong scene pupil")
    result, = offline(escher.grow(saved["gene"]),[dict(saved=saved["state"],scenes=[read(text)])])
    plan = names(result["plans"][0])
    if plan.split()[0]=="skip" or "unknown" in plan:
        raise ValueError("No supported subject. Try fly, fish, spider, bug or ball.")
    file.write_text(svg(240,120,plate(plan)),encoding="utf8",newline="\n")
    print(plan)
    return plan


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,default=Path("escher/scenes"))
    parser.add_argument("--text",help="Draw one new description with the saved pupil")
    parser.add_argument("--file",type=Path,default=Path("escher-sketch.svg"))
    parser.add_argument("--registry", type=Path, help="Try a different pages.json in a separate output directory")
    args = parser.parse_args()
    if args.registry and args.out.resolve() == (ROOT/"escher/scenes").resolve():
        parser.error("Use --out with a separate directory for an alternate registry")
    if args.text:
        draw(args.text,args.out,args.file)
    else:
        for row in build(args.out, args.registry)["runs"]:
            print(row)

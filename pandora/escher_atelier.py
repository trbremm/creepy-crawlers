"""Offline DaVinci anatomy and Escher colour study. Run as a module from the root."""
import base64
import json
import random
import subprocess
from collections import Counter
from math import isclose

from playwright.sync_api import sync_playwright
from escher.pixels import boundary
from mendel import drawing, escher
from .escher_marks import perform, DIR
from .escher_school import ROOT, offline, dump

KIT = "e87b86dcd28791b8bd0f15c6e5580ed848b7c059"
HOME = ROOT / "escher"
OUT = HOME / "atelier"
INK = ("111839 233568 365b96 438dc1 60d4d0 c9ffe3 ff8754 b83b54 "
       "492815 70442a 885c3d 9c754f b58f64 caa87c dbbd90 ead1a2").split()
RGB = [bytes.fromhex(c) for c in INK]
GRID = [[x,y] for y in range(12) for x in range(16)]


def read(path):
    return json.loads(path.read_bytes())


def anatomy(page):
    lab = HOME / "parts_lab"
    dna = read(lab / "mount-0/drawing.json")
    drawing.expand(dna)
    spec = read(lab / "mount-0/anatomy.json")["spec"]
    plans = []
    for i, mount in enumerate((1,5)):
        spec["wing"]["mount"] = mount
        forms = page.evaluate("o=>assemble(o)", dict(spec=spec, forms=dna["forms"]))
        rows = [r for layer,*_ in forms["animal"] for r in forms[layer]]
        expected = read(lab / f"mount-{i}/drawing.json")["forms"]
        fixture = [r for layer,*_ in expected["animal"] for r in expected[layer]]
        for row,ref in zip(rows,fixture,strict=True):
            assert row[0]==ref[0] and row[2:]==ref[2:]
            assert isclose(row[1],ref[1],abs_tol=1e-12,rel_tol=0)
        plans.append(rows)
    assert [a[0] for a,b in zip(*plans) if a != b] == ["wing","wing"]
    return plans,dna


def pen(dna, names):
    pupil = read(DIR / "11.json")
    strokes = {}
    for name in sorted(names):
        forms = {}

        def include(key):
            forms[key] = dna["forms"][key]
            for child,*_ in forms[key]:
                if child in dna["forms"]:
                    include(child)

        include(name)
        commands = drawing.expand(dict(dna,root=name,forms=forms))
        marks = perform(pupil,commands)
        strokes[name] = [dict(points=boundary(cmd,m),width=cmd["width"],fill=cmd["fill"])
                         for cmd,m in zip(commands,marks,strict=True)]
    return strokes


def closest(colour):
    return min(range(len(INK)),key=lambda i: sum((a-b)**2 for a,b in zip(RGB[i],colour)))


def school(page,mode,tube):
    def patches(test):
        data = page.evaluate("o=>samples(o)",dict(mode=mode,tube=tube,test=test))
        return [[x,y,closest(c)] for x,y,c in data]

    train, test = patches(False), patches(True)
    exam = [r[:2] for r in test] + GRID
    flat = Counter(r[2] for r in train).most_common(1)[0][0]

    def score(actions):
        return sum(a==target for a,(_,_,target) in zip(actions,test))

    report = dict(train=len(train),test=len(test),flat=score([flat]*len(test)),runs=[])
    for seed in (11,29,47):
        board = escher.grow(escher.scenes(seed))
        rng = random.Random(seed)
        lessons = [r for _ in range(24) for r in rng.sample(train,len(train))]
        taught, frozen = offline(board,[dict(lessons=lessons,exam=exam),dict(exam=exam)])
        saved = taught["state"]
        if seed==11:
            path = OUT / (mode+("-strip" if tube else "-round")+".json")
            path.write_text(json.dumps(dict(gene=board["gene"],state=saved),
                                       separators=(",",":"))+"\n",encoding="utf8",newline="\n")
            checkpoint = read(path)
            board = escher.grow(checkpoint["gene"])
            saved = checkpoint["state"]
        reversed_y = [[x,11-y] for x,y,_ in test]
        restored, flipped, cut = offline(board,[
            dict(saved=saved,exam=exam),dict(saved=saved,exam=reversed_y),
            dict(saved=saved,probe=dict(inputs=exam[:len(test)],cut=dict(muteMotor=True)))])
        muted = [f["action"] for f in cut["fields"]]
        assert set(muted)=={0}
        assert restored["actions"] == taught["actions"] and restored["state"] == saved
        report["runs"].append(dict(seed=seed,trained=score(restored["actions"]),
                                   naive=score(frozen["actions"]),restart=True,
                                   flipped=score(flipped["actions"]),muted=score(muted)))
        if seed==11:
            paint = ["#"+INK[i] for i in restored["actions"][len(test):]]
    return report,paint


def main():
    OUT.mkdir(exist_ok=True)
    results = dict(kit=KIT)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="msedge")
        page = browser.new_page()
        page.context.set_offline(True)
        for name in ("style/pyro","bodygen/grow","bodygen/davinci","bodygen/leonardo","bodygen/facets"):
            src = subprocess.check_output(["git","show",KIT+":docs/"+name+".js"],cwd=ROOT)
            page.add_script_tag(content=src.decode())
        page.add_script_tag(path=str(HOME/"atelier.js"))
        plans,dna = anatomy(page)
        strokes = pen(dna,{r[0] for r in plans[0]})
        results["plans"] = plans
        for mode in ("facets","pen"):
            ball,rounds = school(page,mode,False)
            tube,strips = school(page,mode,True)
            paints = dict(plate=rounds,skull=rounds,wing=strips)
            output = page.evaluate("o=>compare(o)",dict(mode=mode,plans=plans,paints=paints,strokes=strokes))
            (OUT/(mode+".png")).write_bytes(base64.b64decode(output["png"].split(",")[1]))
            results[mode] = dict(round=ball,strip=tube,checks=output["checks"])
            print(mode,ball,tube,flush=True)
        browser.close()
    dump(OUT/"checks.json",results)


if __name__ == "__main__":
    main()

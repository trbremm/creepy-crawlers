"""One local painting study. Supply a JPEG or replay the aggregate profile."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
from .escher_marks import DIR, perform

HOME = DIR.parent
PEN = DIR/"11.json"


def pen():
    return perform(json.loads(PEN.read_bytes()), [dict(cue=1)])[0]


def render(browser, profile, seed, marks, swap=False):
    with browser.new_context(offline=True) as ctx:
        page = ctx.new_page()
        data = page.evaluate((HOME/"little_tree.js").read_text("utf8"),
                             dict(profile=profile,seed=seed,marks=[None,marks],swap=swap))
        image = base64.b64decode(data.pop("url").split(",")[1])
        return image, data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--seed",type=int,default=11)
    parser.add_argument("--check",action="store_true")
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="msedge",args=["--disable-accelerated-2d-canvas"])
        if args.reference:
            with browser.new_context(offline=True) as ctx:
                url = "data:image/jpeg;base64,"+base64.b64encode(args.reference.read_bytes()).decode()
                profile = ctx.new_page().evaluate((HOME/"paint_eye.js").read_text("utf8"),url)
        else:
            profile = json.loads((HOME/"little_tree/profile.json").read_bytes())
        (args.out/"profile.json").write_text(json.dumps(profile,indent=2)+"\n","utf8")
        marks = pen()
        image, report = render(browser,profile,args.seed,marks)
        (args.out/"tree.png").write_bytes(image)
        report.update(seed=args.seed,sha256=hashlib.sha256(image).hexdigest())
        if args.check:
            replay,_ = render(browser,json.loads((args.out/"profile.json").read_bytes()),args.seed,pen())
            assert replay == image
            swapped,_ = render(browser,profile,args.seed,marks,True)
            cut,_ = render(browser,profile,args.seed,[[0,0]]*len(marks))
            flat,_ = render(browser,dict(profile,grain=0,angle=0),args.seed,marks)
            assert len({image,swapped,cut,flat})==4
            report["replay"] = True
            for key,raw in [("swap",swapped),("cut",cut),("flat",flat)]:
                report[key]=hashlib.sha256(raw).hexdigest()
        browser.close()
        (args.out/"report.json").write_text(json.dumps(report,indent=2)+"\n","utf8")
        print(report)


if __name__=="__main__":
    main()

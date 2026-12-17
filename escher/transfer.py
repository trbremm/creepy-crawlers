"""Frozen transfer probe. Read pinned Git objects, never run a trainer or builder."""
import base64
import hashlib
import json
from pathlib import Path
import subprocess

from playwright.sync_api import sync_playwright

FREEZE = "0809478b1607365c313b77345326afeb1f5febfc"
DAVINCI = "e87b86dcd28791b8bd0f15c6e5580ed848b7c059"
HERE = Path(__file__).resolve().parent
OUT = HERE/"transfer"
SOURCES = {}


def source(rev,path):
    raw = subprocess.check_output(["git","show",rev+":"+path],cwd=HERE.parent)
    SOURCES[path] = hashlib.sha256(raw).hexdigest()
    return raw.decode("utf-8-sig")


def main():
    OUT.mkdir(exist_ok=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="msedge")
        page = browser.new_page()
        page.context.set_offline(True)
        errors = []
        page.on("pageerror",lambda e: errors.append(str(e)))
        for script in ("style/pyro","escher/pupil","escher/engine"):
            page.add_script_tag(content=source(FREEZE,"docs/"+script+".js"))
        for script in ("grow","davinci"):
            page.add_script_tag(content=source(DAVINCI,"docs/bodygen/"+script+".js"))
        data = dict(card=json.loads(source(DAVINCI,"autobrain/bodies/fish.body.json")),
                    shape=json.loads(source(DAVINCI,"bodygen/shapes/fish.shape.json")))
        output = page.evaluate((HERE/"transfer.js").read_text(encoding="utf-8-sig"),data)
        assert not errors,errors
        browser.close()
    report = dict(freeze=FREEZE,davinci=DAVINCI,sha256=SOURCES,**output["result"])
    (OUT/"checks.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf8",newline="\n")
    (OUT/"comparison.png").write_bytes(base64.b64decode(output["png"].split(",")[1]))
    for key,test in report["tests"].items():
        print(key,{k:v for k,v in test.items() if k not in ("native","rows")})


if __name__=="__main__":
    main()

"""Compare the recovered Garden recipe on a new edit using the shared Hive."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def check():
    fixture = json.loads((ROOT/"escher/garden-probe.json").read_bytes())
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="msedge", args=["--disable-accelerated-2d-canvas"])
        page = browser.new_context(offline=True).new_page()
        for js in ("style/pyro", "escher/description", "pattern-garden/patterns",
                   "pattern-garden/inverse", "recursive-hive/discover", "recursive-hive/core"):
            page.add_script_tag(path=str(ROOT/"docs"/(js+".js")))
        recovered = page.evaluate("""async text=>{
          const c=document.createElement('canvas');
          c.width=1200;c.height=780;
          const steps=Garden.parse(text);
          Garden.render(c,Garden.compile(steps,steps.map(()=>24)));
          const pixels=c.getContext('2d').getImageData(0,0,1200,780);
          return (await describeInk(pixels)).text;
        }""", fixture["original"])
        assert recovered == fixture["recovered"]
        result = page.evaluate((ROOT/"escher/probe_check.js").read_text(encoding="utf-8"),
                               dict(original=fixture["original"], recovered=recovered))
        assert result == fixture["main_probe"], result
        print(result["question"]["ask"], result["heldOut"])
        browser.close()


if __name__ == "__main__":
    check()

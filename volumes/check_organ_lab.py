"""Exercise the delivered local page in Chrome and compare with the Python-hosted trial."""
from pathlib import Path
import json
from playwright.sync_api import sync_playwright

here = Path(__file__).parent
report = json.loads((here/"results/organ_swap/report.json").read_text())


def compare(a, b):
    if isinstance(b, dict):
        assert a.keys() == b.keys()
        for key in b:
            compare(a[key], b[key])
    elif isinstance(b, list):
        for x, y in zip(a, b, strict=True):
            compare(x, y)
    elif isinstance(b, float):
        assert abs(a-b) < 1e-10, (a, b)
    else:
        assert a == b


with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome", headless=True)
    for width in (1280, 390):
        page = browser.new_page(viewport={"width": width, "height": 850})
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto((here.parent/"docs/volume/organ-lab.html").resolve().as_uri())
        assert not errors, errors
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        for world in (1, 12, 60):
            page.select_option("#world", str(world))
            row = next(r for r in report["rows"] if r["world"] == world)
            for button in ("transfer", "cold"):
                page.click("#ready")
                assert page.evaluate("animal.trace.length") == row["swap"]
                page.click("#"+button)
                page.click("#step")
                assert page.evaluate("animal.side") == 1
                assert page.evaluate("animal.pulses.at(-1)") == int(button == "transfer")
                page.evaluate("while(animal.trace.length<40) animal.step()")
                assert page.evaluate("animal.pose.food>0") == row["hit" if button == "transfer" else "other"]
                if world == 1:
                    ref = report["example"]["transfer" if button == "transfer" else "resetTarget"]
                    # The saved trace describes the original host, with feedback disconnected.
                    frozen=page.evaluate("""keep=>{
                      const a=hatch(+el('world').value,null);
                      while(a.trace.length<40 && a.pulses.filter(Boolean).length<2)a.step();
                      a.swap(keep);
                      while(a.trace.length<40)a.step();
                      return a.trace;
                    }""",button=="transfer")
                    compare(frozen,ref["trace"])
                    assert frozen != page.evaluate("animal.trace")
                if button == "transfer":
                    assert page.evaluate("""() => {
                      const twin=hatch(+el('world').value);
                      while(twin.trace.length<40)twin.step();
                      return JSON.stringify(twin.trace)===JSON.stringify(animal.trace);
                    }""")
        page.click("#restart")
        page.click("#play")
        page.wait_for_function("animal.trace.length>=2")
        page.click("#play")
        assert not errors, errors
        print(width, "transfer, cold, restart, play and pause passed")
        page.close()
    browser.close()

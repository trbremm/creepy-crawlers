"""Exercise the controls and compare Chrome with the frozen Node runs."""
from pathlib import Path
import json
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
results = root/"volumes/results"
reference = json.loads((results/"lifecycle_controls.json").read_text())
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome",headless=True)
    for width in (1280,390):
        page = browser.new_page(viewport={"width":width,"height":850})
        errors=[]
        page.on("pageerror",lambda e: errors.append(str(e)))
        page.goto((root/"docs/volume/lifecycle-lab.html").as_uri())
        assert not errors,errors
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        assert page.evaluate("preview().r.action")=="wait"
        page.click("#hit")
        assert page.evaluate("preview().r.action")=="replace"
        if width==1280:
            page.screenshot(path=str(results/"lifecycle_lab.png"))
        page.uncheck("#copy")
        assert page.evaluate("preview().r.taste")==1
        page.check("#copy")
        page.click("#step")
        assert page.evaluate("[state.age,historyRows.at(-1).r.taste]")==[1,-1]
        page.click("#restart")
        page.click("#hit")
        assert page.evaluate("preview().r.action")=="repair"
        page.click("#hit")
        page.select_option("#mode","extend")
        page.click("#step")
        assert page.evaluate("state.pairs.length")==2
        page.select_option("#seed","29")
        page.click("#finish")
        assert page.evaluate("historyRows.length")==24
        assert not errors,errors
        if width==1280:
            for line in reference["lines"]:
                net=page.evaluate("""id=>{
                    const {b,g}=pond.lines[id];
                    return pond.schedules(910099,64).reduce((a,w)=>a+pond.life(b,g,w),0)/128;
                }""",line["id"])
                assert abs(net-line["paired"]["full"]["net"])<1e-8
        print(width,"passed")
    browser.close()

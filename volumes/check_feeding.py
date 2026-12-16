from pathlib import Path
import tempfile,json
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    browser=p.chromium.launch(channel="chrome")
    page=browser.new_page(viewport={"width":1280,"height":810})
    errors=[]
    page.on("pageerror",lambda e: errors.append(str(e)))
    page.goto((root/"docs/volume/feeding.html").as_uri())
    page.click("#pause")
    page.click("#reset")
    page.click("#step")
    assert page.evaluate("focus.t===1 && focus.beads.length===1")
    page.click("#bead")
    assert page.evaluate("focus.beads.length===2")
    for _ in range(10):page.click("#step")
    fed=page.evaluate("focus.taken")
    page.click("#reset")
    page.evaluate("for(let i=0;i<12;i++)tick(); draw()")
    print(fed,page.inner_text("#meal"))
    assert fed>page.evaluate("focus.taken")
    page.click("#reset")
    page.evaluate("while(!focus.taken && focus.t<24)tick(); draw()")
    page.screenshot(path=str(Path(tempfile.gettempdir())/"food88.png"))
    # Generation 16 is a frozen population. Compare the same seed without the skin.
    page.evaluate("window.skin=window.HyperBench;window.HyperBench=undefined")
    page.click("#reset")
    for _ in range(16):page.click("#next")
    data=json.loads((root/"volumes/results/food88.json").read_text())
    assert page.evaluate("pop")==data["data"][1]["pop"]
    page.evaluate("window.HyperBench=window.skin")
    page.set_viewport_size({"width":390,"height":800})
    assert page.evaluate("document.documentElement.scrollWidth<=390")
    page.locator("#flow").press("Home")
    page.click("#step")
    assert page.evaluate("focus.x===0")
    page.click("#pause")
    page.wait_for_function("focus.t>2")
    assert not errors,errors
    print("Feeding toy verified")
    browser.close()

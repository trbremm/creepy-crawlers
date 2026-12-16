from pathlib import Path
from playwright.sync_api import sync_playwright
import json
root = Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome")
    page = browser.new_page(viewport={"width":1280,"height":800})
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto((root/"docs/volume/tide.html").as_uri())
    page.click("#pause")
    page.click("#reset")
    print(errors)
    page.locator("canvas").click(position={"x":450,"y":200})
    pressed=page.evaluate("Array.from(focus.u)")
    page.click("#reset")
    page.evaluate("tick();draw()")
    assert pressed!=page.evaluate("Array.from(focus.u)")
    page.click("#reset")
    page.locator("#flow").press("Home")
    page.evaluate("tick();draw()")
    assert page.evaluate("focus.x")==0
    page.click("#reset")
    page.evaluate("for(let i=0;i<48;i++)tick(); draw()")
    assert page.evaluate("focus.cells.every(c=>c.links.length===2)")
    print(page.inner_text("#stats"))
    page.screenshot(path=str(Path.home()/"AppData/Local/Temp/tide-screen.png"))
    # Generation 16 is a frozen population. Compare the same seed without the skin.
    page.evaluate("window.skin=window.HyperBench;window.HyperBench=undefined")
    page.click("#reset")
    for i in range(16):
        page.click("#next")
    data=json.loads((root/"volumes/results/tide85.json").read_text())
    assert page.evaluate("pop")==data[1]["pop"]
    page.evaluate("window.HyperBench=window.skin")
    page.set_viewport_size({"width":390,"height":800})
    assert page.evaluate("document.documentElement.scrollWidth<=390")
    page.click("#pause")
    page.wait_for_function("focus.t>1",timeout=3000)
    assert not errors, errors
    print("Toy matches generation 16, controls and layout checked.")
    browser.close()

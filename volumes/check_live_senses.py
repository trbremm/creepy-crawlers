from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel="chrome")
    page=browser.new_page(viewport={"width":1280,"height":850})
    errors=[]
    page.on("pageerror",lambda e: errors.append(str(e)))
    page.goto((root/"docs/volume/habitats.html").as_uri())
    page.click("#pause")
    page.click("#reset")
    def tap():
        page.click("#faint")
        page.evaluate("for(let i=0;i<9;i++)tick()")
        print(page.inner_text("#gain"),page.inner_text("#reading"))
        return page.evaluate("1-Math.max(...b.length)")
    def rest():
        page.evaluate("for(let i=0;i<100;i++)tick()")
    assert tap()<1e-8
    rest()
    assert tap()>.25
    rest()
    page.click("#forget")
    assert tap()<1e-8
    page.click("#sea")
    page.click("#faint")
    page.evaluate("for(let i=0;i<71;i++)tick()")
    print(page.inner_text("#gain"),page.inner_text("#reading"))
    assert page.evaluate("Habitats.dot(ray,b.h)>.98 && b.net.cells.some(c=>c.sensitivity>1)")
    before=page.evaluate("[b.t,b.xyz,b.h,b.net.cells.map(c=>c.signal)]")
    page.click("#forget")
    assert page.evaluate("[b.t,b.xyz,b.h,b.net.cells.map(c=>c.signal)]")==before
    assert page.evaluate("b.net.cells.every(c=>c.sensitivity===1)")
    assert not errors,errors
    browser.close()


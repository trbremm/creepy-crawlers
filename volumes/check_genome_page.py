"""Optional UI check. Run from the repo root with Playwright and local Chrome."""
from pathlib import Path
from playwright.sync_api import sync_playwright


def exercise(page, period):
    page.select_option("#period", str(period))
    page.click("#pause")
    assert page.inner_text("#pause")=="Play"
    cells = period//2 if period>=8 and period%4==0 else period
    for _ in range(cells+2):
        page.click("#step")
    assert page.locator("canvas").get_attribute("aria-label")==f"Tick 0, cells {cells}, lamp on"
    for t in range(1,2*period+1):
        page.click("#step")
        assert page.evaluate("frame.lamp")==int(t%period==0)
    page.click("#seed")
    for _ in range(cells-2):
        page.click("#step")
    assert page.evaluate("frame.cells.at(-2)")==1
    page.click("#contact")
    page.click("#step")
    assert page.evaluate("frame.cells.every(v=>v===0)")
    page.click("#contact")
    for _ in range(period+1):
        page.click("#step")
    assert page.evaluate("!frame.lamp && !frame.cells.some(Boolean)")
    page.click("#seed")
    assert page.evaluate("frame.lamp===1 && tick===0")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    print(period, cells, "two periods, cut and restart passed", flush=True)


if __name__=="__main__":
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel="chrome",headless=True)
        for width,periods in [(1280,range(4,17,2)),(390,[8,10])]:
            page=browser.new_page(viewport={"width":width,"height":820},reduced_motion="reduce")
            errors=[]
            page.on("pageerror",lambda e: errors.append(str(e)))
            page.goto((Path.cwd()/"docs/volume/genome.html").as_uri())
            page.click("#grow")
            page.wait_for_function("points.length>1")
            for period in periods:
                exercise(page,period)
            assert not errors,errors
            page.close()
        browser.close()

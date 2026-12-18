"""Compare the bundled browser pupils with the saved offline observations."""
import json
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "escher/paper"


def check(browser, width):
    page = browser.new_page(offline=True, viewport=dict(width=width,height=930))
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto((ROOT/"docs/argiope/play.escher-paper.html").as_uri())
    assert not errors, errors
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1")
    fields = page.locator("#settings select")
    page.set_default_timeout(4000)
    seen = []
    trials = json.loads((OUT/"11-vision.json").read_text())
    paper = json.loads((OUT/"11-paper.json").read_text())
    labels = ["Blank","Square","Stairs","Cup","Coil"]
    for i, name in enumerate(labels[1:]):
        fields.nth(0).select_option(index=i)
        for j in range(17):
            fields.nth(2).select_option(index=j)
            text = page.locator("#reading").inner_text()
            assert text.endswith("Reader chose "+labels[trials[17*i+j]["guess"]]+".") , text
            if j==0:
                seen.append(page.locator("canvas#trial").evaluate("c=>c.toDataURL()"))
        fields.nth(2).select_option(index=0)
        for k,mode in enumerate(("live","dry","split")):
            fields.nth(1).select_option(index=k)
            record = paper[mode][i]
            moves = len(record["trace"])-(record["end"]!="limit")
            assert f"after {moves} moves" in page.locator("#reading").inner_text()
        fields.nth(1).select_option(index=0)
    page.click("#restore")
    assert page.locator("#reading").inner_text().startswith("Square requested. Stopped after 12")
    assert not errors, errors
    if width==1240:
        page.evaluate("""async images=>{
            const grid=document.createElement('div');
            grid.id='proof';grid.style='display:grid;grid-template-columns:600px 600px;width:1208px;gap:8px;background:#fff6e3';
            document.body.replaceChildren(grid);
            for (const url of images){
                const pic=new Image();pic.src=url;pic.width=600;grid.append(pic);await pic.decode();
            }
        }""",seen)
        page.locator("#proof").screenshot(path=str(OUT/"proof.png"))
    page.close()
    print(width, "68 reader choices and 12 pen lengths match")


if __name__=="__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="msedge" if sys.platform=="win32" else None)
        for width in (1240,390):
            check(browser,width)
        browser.close()

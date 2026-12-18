"""Run the actual generated experiment offline and compare with saved pupils."""
from playwright.sync_api import sync_playwright
import json
import sys
from .escher_mosaic import ROOT, NAMES

OUT=ROOT/"escher/mosaic"


def check(browser,width):
    results=json.loads((OUT/"11-results.json").read_text())
    page=browser.new_page(offline=True,viewport=dict(width=width,height=950))
    errors=[]
    page.on("pageerror",lambda e: errors.append(str(e)))
    page.goto((ROOT/"docs/argiope/play.escher-mosaic.html").as_uri())
    assert not errors,errors
    page.set_default_timeout(4000)
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1")
    fields=page.locator("#settings select")
    photos=[]
    for j,key in enumerate([2,269,1,261,16,0]):
        fields.nth(0).select_option(index=j)
        raw=results["raw"][key]
        for k,mode in enumerate(["live","bend","rule","cut","birth"]):
            fields.nth(1).select_option(index=k)
            result=results[mode][key]
            count=sum(result["paper"])-sum(raw["paper"])
            text=page.locator("#reading").inner_text()
            assert text.startswith(f'{NAMES[raw["guess"]]} → {NAMES[result["guess"]]} · {count} new'),text
            if (j,k) in [(0,0),(1,0),(2,1),(3,1)]:
                photos.append(page.locator("#trial").evaluate("c=>c.toDataURL()"))
    page.click("#restore")
    first=page.locator("#reading").inner_text()
    page.get_by_text("Use result as paper",exact=True).click()
    assert "0 new" in page.locator("#reading").inner_text()
    page.click("#restore")
    fields.nth(2).select_option(index=1)
    page.get_by_text("Flip cell",exact=True).click()
    assert "0 new" in page.locator("#reading").inner_text()
    canvas=page.locator("#trial")
    box=canvas.bounding_box()
    canvas.click(position=dict(x=154*box["width"]/900,y=112*box["height"]/510))
    assert page.locator("#reading").inner_text()==first
    assert not errors,errors
    if width==1240:
        page.evaluate("""async photos=>{
          const g=document.createElement('div');g.id='proof';
          g.style='display:grid;grid-template-columns:600px 600px;width:1208px;gap:8px;background:#fff3d8';
          document.body.replaceChildren(g);
          for(const url of photos){
            const pic=new Image();pic.width=600;pic.src=url;g.append(pic);await pic.decode();
          }
        }""",photos)
        page.locator("#proof").screenshot(path=str(OUT/"proof.png"))
    page.close()
    print(width,"30 browser comparisons, next step and edits passed")


if __name__=="__main__":
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel="msedge" if sys.platform=="win32" else None)
        for width in (1240,390):
            check(browser,width)
        browser.close()

"""Offline browser checks and proof sheet from real canvases."""
import sys
import json
from playwright.sync_api import sync_playwright
from .escher_wings import ROOT

HOME=ROOT/"escher/wings"


def check(browser,width):
    page=browser.new_page(offline=True,viewport=dict(width=width,height=920))
    page.set_default_timeout(10000)
    errors=[]
    page.on("pageerror",lambda e:errors.append(str(e)))
    page.goto((ROOT/"docs/argiope/play.escher-wings.html").as_uri())
    assert not errors,errors
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1")
    fields=page.locator("#settings select")
    def select(i,j):
        fields.nth(i).select_option(index=j)
        return page.locator("#reading").inner_text()
    def photo():
        return page.locator("#trial").evaluate("c=>c.toDataURL()")
    photos=[]
    select(4,19)
    assert select(3,0).startswith("0 of 1")
    photos.append(photo())
    assert select(3,1).startswith("1 of 1")
    photos.append(photo())
    assert select(3,2).startswith("0 of 1")
    select(3,0)
    select(0,1)
    select(2,1)
    photos.append(photo())
    original=select(5,1)
    assert original==select(5,2)
    assert original!=select(5,0)
    assert select(1,1).startswith("1 of 1")
    assert photo()!=photos[-1]
    select(0,4)
    assert select(5,4).startswith("0 of")
    assert select(5,5).startswith("0 of")
    text=select(5,0)
    assert text.startswith("8 of 8"),text
    photos.append(photo())
    for i,record in enumerate(json.loads((HOME/"mixed.json").read_text())):
        select(0,2+i//4)
        select(2,i//2%2)
        assert f'· {sum(map(sum,record["target"]))} predicted' in select(1,i%2)
    page.click("#restore")
    assert page.locator("#reading").inner_text().startswith("1 of 1")
    assert not errors,errors
    if width==1240:
        page.evaluate("""async photos=>{
          const g=document.createElement('div');g.id='proof';
          g.style='display:grid;grid-template-columns:650px 650px;width:1308px;gap:8px;background:#fff3d8';
          document.body.replaceChildren(g);
          for(const url of photos){
            const pic=new Image();pic.width=650;pic.src=url;g.append(pic);await pic.decode();
          }
        }""",photos)
        page.locator("#proof").screenshot(path=str(HOME/"proof.png"))
    page.close()
    print(width,"surviving rows, stretch, order, cuts and 12 mixed patterns passed")


if __name__=="__main__":
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel="msedge" if sys.platform=="win32" else None)
        for width in (1240,390):
            check(browser,width)
        browser.close()

"""Replay both rooms against a separate backward-in-time evaluator."""
from playwright.sync_api import sync_playwright
import json
import sys
from .causal_dream import ROOT, truth
from .dream_arrivals import rhythms

HOME=ROOT/"escher/dream"


def check(browser,width):
    rooms=json.loads((HOME/"audit-11.json").read_text())["twins"]["worlds"]
    page=browser.new_page(offline=True,viewport=dict(width=width,height=920))
    page.set_default_timeout(12000)
    errors=[]
    page.on("pageerror",lambda e: errors.append(str(e)))
    page.goto((ROOT/"docs/argiope/play.causal-dream.html").as_uri())
    assert not errors,errors
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1")
    fields=page.locator("#settings select")
    def select(i,j):
        fields.nth(i).select_option(index=j)
        assert not errors,errors
    def reading():
        return page.locator("#reading").inner_text()
    def photo():
        return page.locator("#trial").evaluate("c=>c.toDataURL()")
    photos=[]
    start=photo()
    for room,w in enumerate(rooms):
        select(0,room)
        select(1,1)
        assert "C ?" in reading() and "D ?" in reading() and "No links" in reading(),reading()
        select(1,0)
        assert ("B→C (1)" if room==0 else "A→C (2)") in reading(),reading()
        photos.append(photo())
        for q,clamps in enumerate(([1,0,None,None],[1,None,None,None],[0,1,None,None],None)):
            select(2,q)
            query=next(rhythms()) if clamps is None else dict(background=0,steps=12,clamps=clamps)
            expected=truth(w,query)
            for t in ((0,1,2,7,11) if width==1240 else (2,)):
                select(3,t)
                msg=" · ".join("ABCD"[i]+(" on" if bit else " off") for i,bit in enumerate(expected[t]))
                assert "Predicted" in reading() and msg in reading(),(msg,reading())
                page.get_by_text("Reveal outcome",exact=True).click()
                assert "Observed" in reading() and msg in reading(),(msg,reading())
        page.click("#restore")
        assert photo()==start
    assert photos[0]!=photos[1] and not errors
    for room in "CBAD":
        page.select_option("#where",label=room)
        for step in range(6):
            if step>=4:
                assert f"{room} with {step-1} keys" in page.inner_text("#next")
            page.click("#step")
        assert page.inner_text("#history").count("surprise")==3
    page.select_option("#when",index=1)
    for step in range(6):
        page.click("#step")
    assert "surprise" not in page.inner_text("#history")  # late D missed
    page.click("#step")
    assert not page.inner_text("#history") and not errors
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1")
    if width==1240:
        page.evaluate("""async photos=>{
          const g=document.createElement('div');g.id='proof';
          g.style='display:grid;width:900px;gap:8px;background:#fff3d8';
          document.body.replaceChildren(g);
          for(const url of photos){
            const pic=new Image();pic.width=900;pic.src=url;g.append(pic);await pic.decode();
          }
        }""",photos)
        page.locator("#proof").screenshot(path=str(HOME/"proof.png"))
    page.close()
    print(width,"twins, passive, links, questions, reveal and restart passed")


if __name__=="__main__":
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel="msedge" if sys.platform=="win32" else None)
        for width in (1240,390):
            check(browser,width)
        browser.close()

"""Capture the existing offline duet canvas at its native resolution."""
import base64
import sys
from playwright.sync_api import sync_playwright
from .artist_pair import ROOT


def capture(page):
    page.goto((ROOT/"docs/argiope/play.escher-wings.html").as_uri()+"#duet")
    canvas=page.locator("#braid")
    for title,settings in {
        "strands":[(0,0,0),(0,1,0)],
        "layers":[(0,0,i) for i in (1,2,3)],
        "routes":[(0,0,0),(1,0,0),(2,0,0)]
    }.items():
        frames=[]
        for row in settings:
            for field,value in zip(("basis","strand","gain"),row):
                page.select_option("#"+field,index=value)
            frames.append(canvas.evaluate("c=>c.toDataURL()"))
        assert len(set(frames))==len(frames)
        # Keep the common reference once. Stack the complete result rows.
        data=page.evaluate("""async ({frames,reference})=>{
          const sheet=document.createElement("canvas");
          sheet.width=920;
          sheet.height=(reference?230:0)+280*frames.length;
          const g=sheet.getContext("2d");
          for(const [i,src] of frames.entries()){
            const img=new Image();img.src=src;await img.decode();
            if(reference&&!i)g.drawImage(img,0,0);
            g.drawImage(img,0,230,920,280,0,(reference?230:0)+280*i,920,280);
          }
          return sheet.toDataURL().split(",")[1];
        }""",dict(frames=frames,reference=title=="strands"))
        (ROOT/f"escher/duet/{title}.png").write_bytes(base64.b64decode(data))


if __name__=="__main__":
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel="msedge" if sys.platform=="win32" else None)
        capture(browser.new_page(offline=True))
        browser.close()

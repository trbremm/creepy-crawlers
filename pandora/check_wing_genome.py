"""Check the live studio, export full canvases and a crop comparison."""
import base64
import json
import sys
import numpy as np
from playwright.sync_api import sync_playwright
from .artist_pair import ROOT

HOME=ROOT/"escher/butterfly"


def check(browser,width):
    page=browser.new_page(offline=True,viewport=dict(width=width,height=950))
    errors=[]
    page.on("pageerror",lambda e: errors.append(str(e)))
    page.set_default_timeout(60000)
    page.goto((ROOT/"docs/argiope/play.escher-wings.html").as_uri()+"#butterfly")
    assert not errors,errors
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1")
    ref=json.loads((HOME/"reference.json").read_bytes())
    ref.update(json.loads((HOME/"region-reference.json").read_bytes()))
    canvas=page.locator("#cometPlate")
    images={}
    for name in ref:
        page.select_option("#butterflyMode",value=name)
        got=json.loads(canvas.get_attribute("data-measurement"))
        for k in ("xy","pressure"):
            np.testing.assert_allclose(got[k],ref[name][k],atol=1e-10,rtol=0)
        images[name]=canvas.evaluate("c=>c.toDataURL()")
        if width==1240:
            (HOME/f"{name}.png").write_bytes(base64.b64decode(images[name].split(",")[1]))
    assert len(set(images.values()))==len(ref)
    page.select_option("#butterflyMode",value="contour")
    assert canvas.evaluate("c=>c.toDataURL()")==images["contour"] and not errors
    if width==1240:
        data=page.evaluate("""async imgs=>{
          const pics={};
          let left;
          for(const [k,url] of Object.entries(imgs)){
            const pic=new Image();pic.src=url;await pic.decode();pics[k]=pic;
            const crop=document.createElement("canvas");crop.width=640;crop.height=960;
            crop.getContext("2d").drawImage(pic,0,0);
            if(left&&left!==crop.toDataURL())throw Error("reference wing changed");
            left=crop.toDataURL();
          }
          const sheet=document.createElement("canvas");sheet.width=1200;sheet.height=1120;
          const g=sheet.getContext("2d");
          g.fillStyle="#f2dfbc";g.fillRect(0,0,1200,1120);
          const bands=[["Contour","contour","jagged","0","2"],
                       ["Material","light","material","0.55","1.55"],
                       ["Texture","texture","grain","0","1.6"]];
          g.textAlign="center";g.fillStyle="#492c16";
          g.font="bold 44px Georgia";g.fillText("Comet   /   One control at a time",600,63);
          bands.forEach(([name,lo,hi,a,b],i)=>{
            const y=114+i*329;
            g.font="bold 32px Georgia";
            g.fillText(name,600,y+15);
            [lo,"base",hi].forEach((key,j)=>{
              const x=22+389*j;
              g.drawImage(pics[key],811,129,367,227,x,y+34,367,227);
              g.font="bold 26px Georgia";g.fillStyle=j===1?"#614122":"#135b58";
              g.fillText(j===1?"Reference":("× "+(j===0?a:b)),x+183,y+296);
              g.fillStyle="#492c16";
            });
          });
          return sheet.toDataURL();
        }""",images)
        (HOME/"compare.png").write_bytes(base64.b64decode(data.split(",")[1]))
    page.close()
    print(width,"verified")


if __name__=="__main__":
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel="msedge" if sys.platform=="win32" else None)
        for width in (1240,390):
            check(browser,width)
        browser.close()

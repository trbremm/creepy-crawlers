"""An independent distance oracle and the actual offline page."""
import base64
import json
import sys
import numpy as np
from playwright.sync_api import sync_playwright
from .ink_duet import ROOT,unpack,mendel
from .wing_pressure import HOME


def oracle(mask,x,y):
    # All sites, no neighbourhood cutoff.
    sites=np.argwhere(mask)
    return sum(int(np.min(((sites-[y+b,x+a])**2).sum(axis=1))>a*a+b*b)
               for a in range(-16,17) for b in range(-16,17) if a*a+b*b<=256)


def check(browser,width,trial):
    page=browser.new_page(offline=True,viewport=dict(width=width,height=950))
    errors=[]
    page.on("pageerror",lambda e: errors.append(str(e)))
    page.goto((ROOT/"docs/argiope/play.escher-wings.html").as_uri()+"#territory")
    canvas=page.locator("#territory canvas[data-state]")
    def state():
        return json.loads(canvas.get_attribute("data-state"))
    def save(name):
        if width==1240:
            data=canvas.evaluate("c=>c.toDataURL()")
            (HOME/f"{name}.png").write_bytes(base64.b64decode(data.split(",")[1]))
    def expected(t):
        q=trial["log"][t]
        s=state()
        assert s["area"]==q["signals"]["area"] and s["route"]==q["route"]
        np.testing.assert_allclose([s["active"],s["review"]],q["reading"],atol=1e-10)
    expected(24)
    save("local")
    orig=state()
    # Send the canvas a point at its actual CSS scale.
    canvas.evaluate("""c=>{const r=c.getBoundingClientRect(),s=552/336;
        c.dispatchEvent(new MouseEvent("click",{clientX:r.left+(20+130.5*s)*r.width/1120,
        clientY:r.top+(86+88.5*s)*r.height/700}))}""")
    s=state()
    assert s["route"]=="up" and s["active"]==orig["active"],s
    if width==1240:
        mask=unpack(trial["snap"][3]["ink"],trial["w"],trial["h"])
        for hit in (s,orig):
            assert oracle(mask,hit["x"],hit["y"])==hit["area"]
    save("ask")
    page.check("#sever")
    assert state()["route"]=="rest" and state()["active"]==state()["review"]==0
    page.uncheck("#sever")
    page.click("#forkCentre")
    assert state()==orig
    page.select_option("#when",index=1)
    expected(32)
    save("rest")
    assert not errors and page.evaluate("document.documentElement.scrollWidth <= innerWidth+1"),errors
    page.close()
    print(width,"passed")


if __name__=="__main__":
    bad=mendel.write(47,routing=True)
    bad["gain"]=.2
    try:
        mendel.grow(bad)
    except ValueError:
        pass
    else:
        raise AssertionError("invalid contact accepted")
    trial=json.loads((HOME/"Reed-47.json").read_bytes())["area"]
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel="msedge" if sys.platform=="win32" else None)
        for width in (1240,390):
            check(browser,width,trial)
        browser.close()

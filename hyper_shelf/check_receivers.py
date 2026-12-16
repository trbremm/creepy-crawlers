"""Exercise the receiver on the actual toy pages using installed Chrome."""
from playwright.sync_api import sync_playwright
from .check_pages import Files, SITE, ThreadingHTTPServer, partial, threading
import sys

PAGES = ["tentacle/sheared-skin","tentacle/sensory-capacitor","tentacle/contact-integration","tentacle-skin/index","volume/memory-tiers","volume/relations","volume/hive","volume/router","volume/index","volume/lattice","volume/passes","volume/zeta","grammar/index","vision/index","hopper/index","antennae/index","reverse/index","biped/index","energy/index", "fly/rhythm-lab"]


def check(page,name,base):
    errors=[]
    page.on("pageerror",lambda e: errors.append(str(e)))
    page.set_default_timeout(6000)
    page.goto(base+name+".html")
    if name=="volume/router":
        page.click("#advance")
    elif name=="hopper/index":
        page.click("#pause")
        page.locator("#scrub").fill("134")
        page.wait_for_timeout(120)
    elif name=="reverse/index":
        page.wait_for_timeout(800)
    panel=page.locator("[data-receiver]")
    load=panel.locator("#load")
    read=panel.locator("output")
    clear=page.locator("[data-material] button")
    load.click()
    before=read.inner_text()
    load.click()
    panel.locator("#rest").click()
    quiet=read.inner_text()
    panel.locator("#test").click()
    after=read.inner_text()
    clear.click()
    panel.locator("#test").click()
    fresh=read.inner_text()
    print(name,before,quiet,after,fresh,errors[:2],flush=True)
    assert "Pulse" in after and "of 0 loaded" not in fresh
    counts=fresh.split(" · ")[-1].split()
    assert counts[0]==counts[2]
    if name=="volume/lattice":
        # Same frozen input and geometry. Remove only the plastic write after
        # each 10 ms substep, before the next tick can read the stored rest.
        page.evaluate("""() => {
          const tick=HyperSlice.prototype.tick;
          HyperSlice.prototype.tick=function(h){tick.call(this,h);this.rest.fill(0)};
        }""")
        clear.click()
        load.click()
        load.click()
        panel.locator("#rest").click()
        panel.locator("#test").click()
        elastic=read.inner_text()
        print("elastic lattice",elastic,flush=True)
        assert elastic.split(" · ")[-1]==fresh.split(" · ")[-1]
        assert after.split(" · ")[-1]!=fresh.split(" · ")[-1]
        clear.click()
        page.select_option("#what","shown")
        load.click()
        assert read.inner_text()!=before
    if name=="volume/relations":
        # A twist changes the sign at the middle site, preserving both ends.
        def signs(path):
            page.click(f'[data-path="{path}"]')
            clear.click()
            load.click()
            return panel.locator("g path").evaluate_all("nodes=>nodes.map(n=>n.getAttribute('stroke'))")
        a,b=signs("II"),signs("XX")
        assert a[0]==b[0] and a[1]!=b[1] and a[2]==b[2]
    assert not errors,errors[:2]
    page.set_viewport_size(dict(width=390,height=844))
    page.wait_for_timeout(200)
    for box in (panel.bounding_box(),page.locator("[data-material]").bounding_box()):
        assert box['x']>=-1 and box['x']+box['width']<=391,box
    load.click()
    assert 'Loaded' in read.inner_text() and not errors,errors[:2]


def physical(page,name,base):
    errors=[]
    page.on("pageerror",lambda e: errors.append(str(e)))
    page.goto(base+name+".html")
    page.set_default_timeout(7000)
    clear=page.locator("[data-material] button")
    if name=="timeline/index":
        page.wait_for_function("document.querySelector('#still').textContent==='Pause'")
        page.locator("canvas").press("ArrowLeft")
        page.wait_for_timeout(800)
        page.click("#still")
        page.locator("canvas").press("ArrowRight")
        before=page.locator("canvas").screenshot()
        clear.click()
        assert before!=page.locator("canvas").screenshot()
        page.click("#still")
        page.wait_for_function("warmth && Math.max(...warmth)>.01")
        print("wall resumed",flush=True)
    elif name=="tentacle/capsule-shear":
        def shift():
            out=page.locator("#measurements")
            assert float(out.get_attribute("data-volume-drift"))<1e-10
            return float(out.inner_text().split()[2])
        page.locator("#platen-x").press("End")
        page.click("#press")
        held=shift()
        page.click("#release")
        released=shift()
        page.click("#settle")
        quiet=shift()
        clear.click()
        print("capsule",held,released,quiet,shift(),flush=True)
        assert held>released>quiet>0 and shift()==0
        page.locator("#platen-y").press("End")
        page.click("#press")
        assert shift()==0
    else:
        def impacts():
            with page.expect_download() as download:
                page.click("#export")
            import json
            data=json.loads(download.value.path().read_text())
            assert data["floor"]=="hyper-slice-13x8-v1"
            return [next(e for e in row["truth"]["impacts"] if e["kind"]=="target")
                    for row in data["results"]]
        page.click("#rerun")
        first=impacts()
        clear.click()
        page.click("#rerun")
        assert first==impacts()
        times=[e["t"] for e in first]
        print("twin",times,[e["impulse"] for e in first],flush=True)
        assert max(times)-min(times)<.001
        page.locator("#speed").press("ArrowRight")
        assert impacts()!=first
    page.set_viewport_size(dict(width=390,height=844))
    page.wait_for_timeout(300)
    box=page.locator("[data-material]").bounding_box()
    assert box["x"]>=-1 and box["x"]+box["width"]<=391,box
    assert not errors,errors[:2]


PHYSICAL = ["tentacle/capsule-shear","sphero/index","timeline/index"]


def main():
    failed=[]
    with ThreadingHTTPServer(("127.0.0.1",0),partial(Files,directory=str(SITE))) as server:
        threading.Thread(target=server.serve_forever,daemon=True).start()
        with sync_playwright() as pw:
            browser=pw.chromium.launch(channel="chrome")
            for name in sys.argv[1:] or PHYSICAL+PAGES:
                page=browser.new_page(viewport=dict(width=1280,height=900))
                try:
                    run=physical if name in PHYSICAL else check
                    run(page,name,"http://127.0.0.1:%s/"%server.server_port)
                except Exception as e:
                    print("FAIL",name,str(e)[:230],flush=True)
                    failed.append(name)
                finally:
                    page.close()
            browser.close()
        server.shutdown()
    if failed:
        raise SystemExit(str(failed))


if __name__=="__main__":
    main()

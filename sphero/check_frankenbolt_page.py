"""Exercise the actual toy in Chrome and compare the automatic run to the lab."""
from pathlib import Path
import json
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
url = (root/'docs/frankenbolt/index.html').as_uri()
saved = json.loads((root/'sphero/results/phase_orientation.json').read_text(encoding='utf-8'))['live']


def exercise(browser, width):
    p=browser.new_page(viewport={"width":width,"height":840},reduced_motion="reduce")
    errors=[]
    p.on("pageerror",lambda e: errors.append(str(e)))
    p.goto(url)
    assert p.inner_text("#pause")=="Play"
    assert p.evaluate("document.documentElement.scrollWidth <= innerWidth")
    p.click("#step")
    assert p.evaluate("r.t===1")
    if width>800:
        # Keep the original rigid-floor comparison. Test live rolling separately.
        active=p.evaluate("while(r.t<32)tick(); r.x")
        p.evaluate("restart(false,false,null)")
        records=p.evaluate("""() => {
            const results=rows.slice();
            while(r.t<132){tick();results.push(r)}
            return results;
        }""")
        assert abs(active-records[32]['x'])>1e-6
        for a,b in zip(records,saved,strict=True):
            for k in ('x','velocity'):
                assert abs(a.pop(k)-b[k])<1e-10
            assert a=={k:v for k,v in b.items() if k not in ('x','velocity')}, (a,b)
        print('133 ticks match the laboratory',flush=True)
    p.click('#restart')
    p.click('#pause')
    p.click('[data-n="12"]')
    p.evaluate('while(r.t<24)tick()')
    assert p.evaluate('r.plan.target===12')
    p.click('#step')
    assert p.evaluate("r.edit.to===6 && r.packet.id==='B'")
    p.evaluate('while(r.t<36)tick()')
    assert p.evaluate('r.beat && r.pred && r.drive>0')
    p.click('#skip')
    p.evaluate('while(r.t<48)tick()')
    assert p.evaluate('!r.beat && r.pred && r.surprise')
    p.click('[data-n="8"]')
    p.evaluate('while(r.t<73)tick()')
    assert p.evaluate('r.n===4 && !lamp.auto')
    p.click('#auto')
    p.select_option('#speed','85')
    p.click('#restart')
    p.wait_for_function('r.t>=2')
    p.click('#pause')
    assert p.evaluate('lamp.auto && r.n===4')
    assert not errors,errors
    print(width,'controls passed',flush=True)
    p.close()

if __name__=='__main__':
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel="chrome",headless=True)
        for width in (1280,390):
            exercise(browser,width)
        browser.close()

"""Run the hot/cold journeys offline or pass the published pillbug URL."""
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright

url = sys.argv[1] if len(sys.argv)>1 else (Path(__file__).resolve().parents[1]/"docs/pillbug/index.html").as_uri()
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome", headless=True)
    p = browser.new_page(viewport={"width":1220,"height":800}, reduced_motion="no-preference")
    errors = []
    p.on("pageerror",lambda e: errors.append(str(e)))
    for kind, expected in [("smooth","5.3 s"),("gap","8.4 s")]:
        p.goto(url+"?scent="+kind)
        p.wait_for_function("document.querySelector('#gardenStatus').hidden")
        assert p.input_value("#scentMode")=="eye"
        p.wait_for_function("document.querySelector('#trend').value.includes('Sheltered')",timeout=20000)
        print(kind,p.inner_text("#time"),p.inner_text("#energySpent"))
        assert p.inner_text("#time")==expected
        assert p.get_attribute("#warmer","d")
        if kind=="smooth":
            p.select_option("#scentMode","off")
            assert p.is_hidden("#nose")
            p.wait_for_function("document.querySelector('#time').textContent==='6.2 s'")
            p.set_viewport_size({"width":375,"height":800})
        else:
            assert p.get_attribute("#colder","d")
            assert p.evaluate("document.querySelector('aside').scrollWidth<=document.querySelector('aside').clientWidth")
            p.select_option("#scentMode","reverse")
            assert p.is_visible("#nose")
    assert not errors,errors
    browser.close()

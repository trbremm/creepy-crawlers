"""Exercise the missing-knock toy at desktop and phone widths."""
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright

url = (Path(__file__).resolve().parents[1]/'docs/frankenbolt/ear.html').as_uri()
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel='chrome', headless=True)
    for width in (1280,390):
        page = browser.new_page(viewport=dict(width=width,height=840), reduced_motion='reduce')
        errors=[]
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.goto(url)
        assert not errors, errors
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        page.click('#send')
        assert 'No unique' in page.inner_text('#reply')
        for _ in range(4):
            page.click('#teach')
            print(width,page.inner_text('#progress'))
        assert page.evaluate('line.branches.size') == 4
        page.click('#send')
        assert page.evaluate('world.parked')
        page.click('#step')
        assert page.evaluate('world.brain.t===1')
        if len(sys.argv)>1:
            page.locator('#stage').screenshot(path=sys.argv[1]+str(width)+'.png')
        for name in ('stop','again','me','here'):
            page.select_option('#word',name)
            for i in range(-1,5):
                page.select_option('#loss',str(i))
                page.click('#send')
                assert page.evaluate('read.answer') == name
        assert not page.evaluate('world.parked')
        page.click('#pause')
        page.wait_for_function('world.brain.t>8')
        page.click('#erase')
        assert page.evaluate('line.sites.length===0')
        page.click('#listen')
        assert page.evaluate('read.answer') == 'again'
        assert '0.441' in page.inner_text('#verdict')
        page.locator('#gain').press('Home')
        assert page.evaluate('read.answer') is None
        assert '0.012' in page.inner_text('#verdict')
        page.select_option('#scene','13217007')
        assert '3 physical' in page.inner_text('#verdict')
        assert page.evaluate("read.answer==='stop' && !world.parked")
        if len(sys.argv)>1:
            page.locator('#stage').screenshot(path=sys.argv[1]+'weak'+str(width)+'.png')
        # Preserve the frozen ear's original two numerical checks separately.
        page.reload()
        page.evaluate("""() => { HyperBench.volume = (_,h) => new Float64Array(h.length) }""")
        page.click('#listen')
        assert '0.362' in page.inner_text('#verdict')
        page.locator('#gain').press('Home')
        assert '0.009' in page.inner_text('#verdict')
        assert not errors, errors
        page.close()
    browser.close()

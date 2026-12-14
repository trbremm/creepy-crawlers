"""Run against local docs or published /ouroboros/."""
from playwright.sync_api import sync_playwright
import sys

with sync_playwright() as pw:
    browser = pw.chromium.launch(channel='chrome')
    for width in (390,1280):
        p = browser.new_page(viewport=dict(width=width,height=890))
        p.set_default_timeout(7000)
        errors = []
        p.on('pageerror',lambda e: errors.append(str(e)))
        p.on('response',lambda r: errors.append(r.url) if r.status>=400 else None)
        p.goto(sys.argv[1]+'metabolism.html',wait_until='networkidle')
        for _ in range(4):
            p.click('#step')
        assert '274' in p.inner_text('#status')
        p.click('#suspended')
        p.click('#step')
        assert '267' in p.inner_text('#status')
        p.click('#back')
        p.click('#suspended')
        p.click('#step')
        assert '122' in p.inner_text('#status')
        p.click('#inherit')
        assert p.locator('#shelf option').count()==1
        p.click('#forget')
        assert p.locator('#shelf option').count()==0
        assert p.evaluate('document.documentElement.scrollWidth <= innerWidth')
        if width==1280 and len(sys.argv)>2:
            p.screenshot(path=sys.argv[2])
        p.goto(sys.argv[1]+'lab.html#panels',wait_until='networkidle')
        assert '-76' in p.inner_text('#profit')
        p.select_option('#clock',index=1)
        assert '936' in p.inner_text('#profit')
        assert not errors,errors
        print(width,'interrupt, resume, inherit, forget, feedback passed')
    browser.close()

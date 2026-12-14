"""Run against localhost or the published /ouroboros/ route."""
import sys
from playwright.sync_api import sync_playwright

base = sys.argv[1]
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel='chrome')
    for width in (390,1280):
        for theme in ('light','dark'):
            p = browser.new_page(viewport=dict(width=width,height=890),color_scheme=theme)
            p.set_default_timeout(5000)
            errors = []
            p.on('pageerror',lambda e: errors.append(str(e)))
            p.on('response',lambda r: errors.append(r.url) if r.status>=400 else None)
            def finish():
                for _ in range(10):
                    if p.is_disabled('#step'):
                        return
                    p.locator('#step').evaluate('b=>b.click()')
                raise AssertionError('no stop')
            for path in ('','lab.html'):
                p.goto(base+path,wait_until='networkidle')
                p.wait_for_selector('#world option',state='attached')
                assert p.evaluate('document.documentElement.scrollWidth <= innerWidth')
                p.click('#run')
                p.click('#run')
                p.select_option('#world','deep')
                finish()
                assert 'agree' in p.inner_text('#report')
                p.click('#clear')
                for name in ('one','zero','zero'):
                    p.click('#'+name)
                assert 'agree' in p.inner_text('#report')
                p.select_option('#target','wire')
                assert 'step 1' in p.inner_text('#report')
                p.click('#reset')
                if path:
                    p.select_option('#arm','cut')
                    finish()
                    assert 'step 3' in p.inner_text('#report')
                    p.select_option('#arm','child')
                    p.select_option('#world','inverse')
                    finish()
                    assert 'step 5' in p.inner_text('#report')
                    p.select_option('#alarm','cutEcho')
                    p.click('#retry')
                    assert 'step 5' in p.inner_text('#report')
                    p.select_option('#alarm','child')
                    p.click('#retry')
                    assert 'agree' in p.inner_text('#report')
                    p.check('#damage')
                    assert 'step 5' in p.inner_text('#report')
                assert not errors,errors
                print(width,theme,path,'passed')
            p.close()
    browser.close()

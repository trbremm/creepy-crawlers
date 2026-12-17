import json
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
rows=json.loads((root/'escher/ears/exam.json').read_bytes())
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel='msedge',headless=True)
    t=browser.new_page(reduced_motion='reduce')
    t.set_default_timeout(5000)
    errors=[]
    t.on('pageerror',lambda e: errors.append(str(e)))
    t.goto((root/'docs/escher/index.html').as_uri()+'#ears')
    assert not errors,errors
    assert t.locator('#learned').is_checked()
    for width,key in [(2,'ordered11'),(3,'triple11')]:
        guesses=t.evaluate('([xs,n])=>xs.map(x=>hearEnglish(x,n))',[[r['text'] for r in rows],width])
        assert guesses==[r[key] for r in rows]
    print('Browser matches all',len(rows),'frozen guesses')
    before=t.locator('#subject').input_value()
    t.click('#drawRequest')
    print(t.inner_text('#response'))
    assert t.locator('#subject').input_value()==before
    t.click('#applyEar')
    assert t.locator('#subject').input_value()=='fish'
    assert t.locator('#medium').input_value()=='glass'
    t.fill('#request','Paint a moth under glass lit from the lower right')
    t.click('#drawRequest')
    assert t.is_visible('#applyEar')
    t.fill('#request','Draw a dragon')
    assert not t.is_visible('#applyEar')
    t.click('#earChallenge')
    assert '180\u00b0' in t.inner_text('#response')
    t.select_option('#earWidth','3')
    assert not t.is_visible('#applyEar')
    t.click('#drawRequest')
    assert 'light 0\u00b0' in t.inner_text('#response')
    t.click('#applyEar')
    assert t.locator('#release').input_value()=='left'
    assert t.locator('#sun').input_value()=='0'
    t.uncheck('#learned')
    t.fill('#request','Draw a moon moth under glass with light from the upper left.')
    t.click('#drawRequest')
    assert t.locator('#subject').input_value()=='moth'
    assert t.locator('#sun').input_value()=='225'
    assert not errors, errors
    print('Preview, apply, edit invalidation and grammar passed.')
    browser.close()

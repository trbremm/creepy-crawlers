"""Play the delivered static toy in a local Chrome installation."""
from pathlib import Path
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1] / 'docs' / 'colony'
errors = []
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel='chrome')
    page = browser.new_page()
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.set_default_timeout(2500)
    click = page.click
    body = page.inner_text
    for width, theme in [(1250,'light'), (390,'dark'), (390,'light'), (1250,'dark')]:
        page.set_viewport_size(dict(width=width, height=900))
        page.emulate_media(color_scheme=theme)
        page.goto((root/'index.html').as_uri())
        assert not errors, errors
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        assert 'Answer —' in body('#score')
        page.select_option('#kind','11')
        click('#add')
        assert 'No bond' in body('#binding')
        page.select_option('#kind','10')
        click('#add')
        assert 'P2' in body('#binding')
        click('#pause')
        click('#step')
        page.select_option('#lens','P1')
        assert 'P2' not in body('#trace') and 'target' not in body('#score')
        page.select_option('#lens','all')
        click('#compile')
        click('#cut')
        assert 'cut' in body('#trace')
        click('#residents button:nth-child(3)')
        click('#grow')
        click('#expand')
        assert '0110' in body('#tree')
        click('#bits button')
        assert '100 → 0' in body('#copy'), (body('#copy'),errors,body('#bits'))
        click('#bits button')
        click('#reuse')
        assert 'Bound to C' in body('#binding')
        click('#talk')
        assert 'Answer 0' in body('#score')
        click('#talk')
        page.locator('#price').press('End')
        assert 'budget' in body('#trace')
        page.goto((root/'lab.html').as_uri())
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        assert '6/8' in body('#counts') and body('#counts').count('8/8')==2, body('#counts')
        click('#order')
        assert body('#counts').count('8/8')==3
        click('#bond')
        page.locator('#price').press('End')
        assert '8/8' not in body('#counts')
        assert not errors, errors
        print(width, theme, 'ok')
    browser.close()

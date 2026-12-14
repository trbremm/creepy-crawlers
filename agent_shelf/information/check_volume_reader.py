"""Regression test for the delivered local toy, following volumes/check_organ_lab.py."""
from pathlib import Path
from playwright.sync_api import sync_playwright

url = (Path(__file__).resolve().parents[2]/'docs/volume/branch.html').as_uri()
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel='chrome',headless=True)
    for width in (1280,390):
        page = browser.new_page(viewport=dict(width=width,height=850))
        errors = []
        page.on('pageerror',lambda e: errors.append(str(e)))
        page.goto(url)
        assert not errors, errors
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        caption = page.locator('figcaption')
        assert caption.inner_text() == 'bell gave 0, horn gave 0 → close'
        page.get_by_label('Flip bell').click()
        assert caption.inner_text() == 'bell gave 1, drum gave 1 → open'
        page.locator('#move').click()
        assert page.locator('#verdict').inner_text() == 'The reader found bell on line 3 and drum on line 2.'
        page.get_by_label('Right name').fill('bell')
        assert 'different' in caption.inner_text()
        page.get_by_label('Right name').fill('bells')
        assert caption.inner_text() == 'bell gave 1, bells gave 1 → open'
        page.get_by_label('Flip horn').click()
        assert caption.inner_text().endswith('open')
        page.get_by_label('Flip bells',exact=True).click()
        assert caption.inner_text().endswith('close')
        tapes = page.locator('#tapes')
        assert tapes.text_content().endswith('Ask print1  →  0')
        raw = '>>>print1=0\n>>> print                 = 1\n>>> print0=0\n>>> print( print )'
        page.locator('#prompt').fill(raw)
        assert tapes.text_content() == '1   print1  →  0\n2   print  →  1\n3   print0  →  0\nAsk print  →  1'
        page.locator('#reset').click()
        assert tapes.text_content().endswith('Ask print1  →  0')
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        assert not errors, errors
        print(width,'passed')
        page.close()
    browser.close()

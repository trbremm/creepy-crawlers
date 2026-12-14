"""Exercise the delivered controls against the Python experiment, locally or on Pages."""
import json
from pathlib import Path
import sys

from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parents[1]
url = (sys.argv[1] if len(sys.argv) > 1 else (ROOT / 'docs/scavenger/index.html').as_uri()) + '#challenge'
saved = json.loads((ROOT / 'echo_challenge/evidence.json').read_text())
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel='chrome')
    for width in (390, 1250):
        page = browser.new_page(viewport=dict(width=width, height=920))
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.on('response', lambda r: errors.append(r.url) if r.status >= 400 else None)
        page.set_default_timeout(6000)
        page.goto(url)
        lab = page.locator('#challenge')

        def check(expected, total=30):
            label = lab.locator('output').inner_text()
            assert f'{len(expected)} of {total} false' in label and '4 of 4 true' in label, label
            actual = lab.locator('samp').text_content()
            assert actual == (' '.join(sorted(expected)) or 'None'), actual

        lab.get_by_text('Silence', exact=True).click()
        check([])
        lab.get_by_text('Follow the trail').click()
        check(saved['arms']['long']['rejected'])
        lab.locator('select').select_option('6')
        check([k for k, v in saved['fresh'].items() if v[2]], 63)
        lab.get_by_text('Seven ticks').click()
        check([k for k, v in saved['fresh'].items() if v[1]], 63)
        lab.locator('select').select_option('5')
        for bits, expected in saved['fixed'].items():
            lab.locator('input').fill(bits)
            check(expected)
        assert not errors, errors
        print(width, 'all 128 short challenges and both widths passed')
        page.close()
    browser.close()

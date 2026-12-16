import json, tempfile, math
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
runs=json.loads((root/'volumes/results/inherit95_test.json').read_text())['results']
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel='chrome')
    page=browser.new_page(viewport={'width':1280,'height':920})
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.goto((root/'docs/volume/inheritance.html').as_uri())
    page.set_default_timeout(5000)
    page.click('#pause')
    page.click('#reset')
    page.click('#faint')
    page.evaluate('for(let i=0;i<71;i++)tick()')
    print(errors,page.inner_text('#reading'),page.inner_text('#genes'))
    page.screenshot(path=str(Path(tempfile.gettempdir())/'inherit95.png'))
    page.click('#clear')
    page.evaluate('for(let i=0;i<39;i++)tick()')
    print(page.evaluate('b.net.cells.map(c=>[c.role,c.memory])'))
    assert page.evaluate('b.net.cells.some(c=>c.read&&c.memory>1)&&b.net.cells.filter(c=>c.write).every(c=>Math.abs(c.memory)<.1)')
    page.click('#forget')
    assert page.evaluate('b.net.cells.every(c=>!c.memory)&&!b.net.plastic.level')
    for kind,seed in [('larva',29),('polyp',11)]:
        row=next(x for x in runs if x['kind']==kind and x['arm']=='pool' and x['seed']==seed)
        page.click('#sea' if kind=='larva' else '#pond')
        page.click('#life')
        page.wait_for_function('b.t>1')
        page.click('#pause')
        page.evaluate('for(let i=0;i<670&&life.fuel>0;i++)tick()')
        print(page.inner_text('#fuel'))
        assert page.evaluate('b.t')==math.ceil(row['trials'][0]['live'])
    page.click('#reset')
    page.click('#action')
    page.evaluate('for(let i=0;i<12;i++)tick()')
    print(page.inner_text('#reading'))
    page.click('#life')
    page.click('#life')
    assert page.evaluate('!life')
    page.set_viewport_size({'width':390,'height':850})
    assert page.evaluate('document.documentElement.scrollWidth<=390')
    assert not errors,errors
    browser.close()

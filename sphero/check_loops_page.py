from pathlib import Path
from playwright.sync_api import sync_playwright
import sys
root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel='chrome',headless=True)
    for width,path in [(1280,'docs/frankenbolt/loops.html'),(390,'sphero/results/frankenbolt-loops.html')]:
        p=browser.new_page(viewport=dict(width=width,height=820))
        p.set_default_timeout(5000)
        errors=[]
        p.on('pageerror',lambda e: errors.append(str(e)))
        p.goto((root/path).as_uri())
        assert not errors,errors
        assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
        print(width,p.inner_text('#result'),p.inner_text('#explain'))
        print(p.evaluate('scene.run.events.map(e=>[e.start,e.grew,e.after])'))
        if len(sys.argv)>2:
            p.locator('#stage').screenshot(path=sys.argv[2]+str(width)+'.png')
        p.click('#next')
        print(p.inner_text('#explain'))
        p.click('#prev')
        p.locator('#freq').press('Home')
        for _ in range(4):p.locator('#freq').press('ArrowRight')
        assert p.inner_text('#hz')=='8 Hz'
        for _ in range(2):
            p.click('#extra')
            p.click('#next')
            print(p.inner_text('#explain'))
        if len(sys.argv)>1:
            p.set_input_files('#file',sys.argv[1])
            p.wait_for_function('scene.title==="Imported motion"')
            print(p.inner_text('#info'),p.inner_text('#result'))
            assert p.evaluate('scene.run.rings.length===1 && scene.run.rings[0].d===2')
        p.click('#clear')
        assert p.evaluate('!scene && !saved.length')
        assert not errors,errors
        p.close()
    browser.close()

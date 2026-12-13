"""Test actual pages, CSV round trip and synthetic browser motion events."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import sys

root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel='chrome',headless=True)
    for width,path in [(1280,'docs/frankenbolt/motion.html'),(390,'sphero/results/frankenbolt-motion.html')]:
        p=browser.new_page(viewport=dict(width=width,height=820))
        errors=[]
        p.on('pageerror',lambda e: errors.append(str(e)))
        p.goto((root/path).as_uri())
        assert not errors,errors
        assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
        before=p.inner_text('#result')
        if len(sys.argv)>1:
            p.locator('#stage').screenshot(path=sys.argv[1]+str(width)+'.png')
        p.locator('#freq').press('End')
        assert p.inner_text('#result')!=before
        print(width,before,p.inner_text('#result'))
        p.click('#extra')
        assert p.evaluate('extra')
        with p.expect_download() as download:
            p.click('#save')
        p.click('#clear')
        assert p.evaluate('saved.length===0')
        p.set_input_files('#file',download.value.path())
        p.wait_for_function('saved.length===600')
        assert 'Imported' in p.inner_text('#info')
        p.evaluate("""() => {
          window.DeviceMotionEvent=class {static async requestPermission(){return 'granted'}};
        }""")
        p.click('#start')
        p.click('#cancel')
        assert p.evaluate('timer===null && !buffer.length')
        if width==390:
            p.click('#start')
            p.evaluate("""() => {
              const handle=setInterval(()=>{
                if(!timer){clearInterval(handle);return}
                const e=new Event('devicemotion');
                e.accelerationIncludingGravity={x:Math.sin(performance.now()/80),y:0,z:9.8};
                dispatchEvent(e);
              },20);
            }""")
            p.wait_for_function('timer===null',timeout=16000)
            print(p.inner_text('#info'))
            assert p.evaluate('saved.length>200 && !buffer.length')
            assert 'Phone motion' in p.inner_text('#info')
        assert not errors,errors
        p.close()
    browser.close()

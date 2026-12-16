"""Try the material controls on every standalone edition, using local files."""
from playwright.sync_api import sync_playwright
from .standalone import OUT
from .check_pages import Files, SITE
from functools import partial
from http.server import ThreadingHTTPServer
import threading

CONTROLS = {'mothlight':'#start', 'rings':'#bumpB','join':'[data-wire=aligned]', 'context':'#demo'}


def check(page, path, base):
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)[:140]))
    page.on('requestfailed', lambda r: errors.append(r.url[:145]))
    page.set_default_timeout(2500)
    page.goto(base+path.relative_to(SITE).as_posix() if path.stem=='arms' else path.as_uri())
    name = path.stem
    action = CONTROLS.get(name, '#peak' if name.startswith('toddler') else '#step')
    panel = page.locator('[data-material]')
    receiver = page.locator('[data-receiver]')
    if name=='arms':
        games=page.locator('#games button')
        games.nth(3).wait_for(timeout=12000)
        for i in range(4):
            page.locator('#returnBend').set_checked(i%2==0)
            games.nth(i).click()
            panel.locator('button').click()
            page.wait_for_function("""() => parseFloat(document.querySelector('[data-material]').shadowRoot.querySelector('output').textContent)>0""")
            print(games.nth(i).inner_text(),panel.locator('output').all_text_contents())
    elif name=='sketch':
        page.locator('#post').fill('4')
        page.locator('#pull').click()
        page.wait_for_timeout(200)
        peak=page.evaluate('rails[4]')
        page.locator('#letGo').click()
        assert 0<page.evaluate('rails[4]')<peak
        panel.locator('button').click()
        assert page.evaluate('rails[4]')==0
    elif name=='index':
        page.locator('#reverseWave').click()
        page.wait_for_timeout(350)
        page.locator('#pause').click()
        print('schools',panel.locator('output').all_text_contents())
        assert float(panel.locator('output').first.inner_text().strip('%'))>0
    elif receiver.count():
        receiver.locator('#load').click()
        first = receiver.locator('output').inner_text()
        assert 'Loaded' in first, first
        receiver.locator('#load').click()
        receiver.locator('#rest').click()
        quiet = receiver.locator('output').inner_text()
        receiver.locator('#test').click()
        assert 'Pulse' in receiver.locator('output').inner_text()
        panel.locator('button').click()
        assert receiver.locator('svg g path').count() == 0
        page.locator(action).click()
        if name.startswith('toddler'):
            page.locator('input').fill('0')
        receiver.locator('#load').click()
        print(name, first, quiet, receiver.locator('output').inner_text())
    else:
        page.locator(action).click()
        page.wait_for_function("""() => parseFloat(document.querySelector('[data-material]').shadowRoot.querySelector('output').textContent)>0""")
        print(name, panel.locator('output').all_text_contents())
        page.locator('#returnBend').uncheck()
        page.locator(action).click()
        page.locator('#returnBend').check()
        if name in ('tape','carry','growth'):
            reads=page.evaluate("""() => {
              function probe(alt,enabled,clear){
                document.querySelector('#returnBend').checked=enabled
                let signal
                const test=new Attempt({reset(){},act(v){signal=v;return {move:0}}},3)
                for(let i=0;i<24;i++){
                  test.cells[test.pos]=alt && i%2?[0,1,0]:[1,0,0]
                  test.step(null,0)
                }
                if(clear)HyperBench.clear()
                test.cells[test.pos]=[0,0,1]
                test.step(null,0)
                return signal[0]
              }
              return [probe(false,true,false),probe(true,true,false),probe(false,false,false),probe(false,true,true)]
            }""")
            print(name,reads)
            assert reads[0]>reads[1]>0 and reads[2:]==[0,0]
    panel.locator('button').click()
    page.set_viewport_size({'width':390,'height':844})
    page.wait_for_timeout(120)
    width = page.evaluate('document.documentElement.scrollWidth')
    assert not errors, errors
    assert width <= 391, width


if __name__ == '__main__':
    failed = []
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(Files,directory=str(SITE)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    base=f'http://127.0.0.1:{server.server_port}/'
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel='chrome')
        for path in [SITE/'schools/index.html',SITE/'vivarium/sketch.html',*sorted(OUT.glob('*.html'))]:
            page = browser.new_page()
            try:
                check(page, path, base)
            except Exception as e:
                print('FAIL',path.stem,str(e)[:190],flush=True)
                failed.append(path.stem)
            finally:
                page.close()
        browser.close()
    server.shutdown()
    assert not failed, failed

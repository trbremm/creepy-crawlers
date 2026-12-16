"""Exercise both delivered views. Requires local server and Playwright with Chrome."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
D=Path(__file__).resolve().parent
url='http://127.0.0.1:8140/volume/reread.html'
with sync_playwright() as p:
    browser=p.chromium.launch(channel='chrome',headless=True)
    page=browser.new_page(viewport={'width':1340,'height':820})
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    def show():
        print(errors[:2],page.inner_text('#out'),page.inner_text('#stats'),page.inner_text('#clock'))
    page.goto(url)
    page.wait_for_timeout(2000)
    show()
    page.screenshot(path=str(Path.home()/'AppData/Local/Temp/reread.png'))
    assert not errors,errors[:2]
    assert '011110' in page.inner_text('#out')
    page.locator('summary').first.click()
    with page.expect_download() as save:
        page.click('#download')
    assert save.value.suggested_filename=='crawler-011110.py'
    assert 'def move(' in Path(save.value.path()).read_text()
    page.locator('summary').first.click()
    page.click('#both')
    show()
    page.click('#flip')
    page.fill('#a','It moves toward food and moves away from predators')
    page.fill('#b','Crowded nerves with high impulses')
    page.click('#grow')
    page.wait_for_function("document.querySelector('#status').textContent.includes('scores')")
    print(page.inner_text('#status'))
    show()
    page.click('#next')
    page.click('#again')
    page.locator('#edits button').first.click()
    show()
    page.goto(url+'?lab')
    show()
    assert '259 food' in page.inner_text('#stats')
    page.click('#bypass')
    assert '188 food' in page.inner_text('#stats')
    page.click('#change')
    show()
    assert '182 food' in page.inner_text('#stats')
    page.click('#bypass')
    show()
    assert '230 food' in page.inner_text('#stats')
    page.click('#review')
    assert '182 food' in page.inner_text('#stats')
    print(ascii(page.inner_text('#answers')))
    page.evaluate("""()=>{
        for(const name of Object.keys(shelf.questions)){
            $('team').value=name
            for(let i=0;i<16;i++){
                $('source').value=String(i)
                send()
                $('review').click()
                if(bits.join('')!==source.join('')) throw Error(name+' '+i)
            }
        }
    }""")
    page.select_option('#source','6')
    page.select_option('#team','direct29')
    page.set_viewport_size({'width':390,'height':800})
    assert page.evaluate('document.documentElement.scrollWidth<=390')
    cases=page.evaluate("""()=>Array.from({length:64},(_,i)=>{
       const g=compile(fromId(i)), m=E.moves(g)
       return [E.develop(g[0].net).links,m,worlds.reduce((s,w)=>s+E.run(m,w).n,0)]
    })""")
    for (links,m,meals),w in zip(cases,json.loads((D/'worlds.json').read_text())):
        assert links==w['links'] and meals==w['meals']
        assert max(abs(x-y) for a,b in zip(m,w['m']) for x,y in zip(a,b))<1e-8
    assert not errors,errors
    browser.close()


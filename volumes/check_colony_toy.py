"""Run python volumes/check_colony_toy.py from the root with Chrome and Playwright."""
from pathlib import Path
from playwright.sync_api import sync_playwright

url=(Path.cwd()/'docs/volume/colonies.html').as_uri()
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel='chrome',headless=True)
    for width in [1280,390]:
        p=browser.new_page(viewport=dict(width=width,height=840),offline=True)
        errors=[]
        p.on('pageerror',lambda e: errors.append(str(e)))
        p.clock.install()
        p.goto(url)
        assert not errors,errors
        p.clock.pause_at(p.evaluate('Date.now()+500'))
        p.click('#grow')
        p.click('#play')
        assert p.evaluate('steps[stage]')==1
        for _ in range(5):p.click('#step')
        assert p.evaluate('steps[stage]')==10
        p.click('#send')
        def finish():
            p.clock.run_for(4400)
            return p.evaluate('[tick,trace,document.getElementById("answer").textContent]')
        t,first,answer=finish()
        print(width,t,first,ascii(answer))
        assert t==11 and answer.split()==['A','+','B','−']
        p.click('#a')
        _,a,answer=finish()
        assert a!=first and answer.split()==['A','−','B','−']
        p.click('#b')
        _,b,answer=finish()
        assert b!=a and answer.split()==['A','−','B','+']
        p.click('#a')
        _,both,answer=finish()
        assert answer.split()==['A','+','B','+']
        for _ in range(23):p.locator('#height').press('ArrowLeft')
        _,moved,answer=finish()
        assert moved!=both
        p.locator('#reach').press('End')
        p.click('#send')
        _,spaced,answer=finish()
        assert spaced!=moved
        p.click('#reset')
        p.click('#send')
        assert finish()[1]==first
        def message(expected):
            p.click('#express')
            assert finish()[1]==first
            assert p.locator('#translated').inner_text().endswith('Reply '+expected)
        message('+')
        p.check('#early')
        message('−')
        if width==1280:p.screenshot(path='volumes/results/transcript_view.png')
        p.uncheck('#late')
        message('−')
        p.check('#invert')
        message('+')
        p.uncheck('#early')
        assert p.is_disabled('#express')
        p.click('#send')
        assert finish()[1]==first and p.locator('#translated').inner_text()=='Message expired'
        c=p.locator('canvas')
        c.scroll_into_view_if_needed()
        box=c.bounding_box()
        x,y=box['x']+box['width']/2,box['y']+box['height']/2
        p.mouse.move(x,y);p.mouse.down();p.mouse.move(x+55,y+12);p.mouse.up()
        assert p.evaluate('az!==.38 && document.documentElement.scrollWidth<=innerWidth')
        assert not errors,errors
        p.close()
    browser.close()

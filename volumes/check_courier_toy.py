"""Exercise the actual offline page with Chrome, from the repository root."""
from pathlib import Path
from playwright.sync_api import sync_playwright

url = (Path.cwd()/'docs/volume/couriers.html').as_uri()
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel='chrome',headless=True)
    for width in [1280,390]:
        p = browser.new_page(viewport=dict(width=width,height=890),offline=True)
        errors=[]
        p.on('pageerror',lambda e: errors.append(str(e)))
        p.clock.install()
        p.goto(url)
        assert not errors,errors
        p.clock.pause_at(p.evaluate('Date.now()+500'))
        p.click('#step')
        assert p.evaluate('history[0].packets')==[3,0]
        assert p.locator('#m0').inner_text()=='Scent + → across'
        for _ in range(4):p.click('#step')
        assert p.locator('#m0').inner_text()=='Scent − → across'
        if width==1280:p.screenshot(path='volumes/results/courier_view.png')
        p.click('#reset')
        canvas=p.locator('canvas')
        canvas.scroll_into_view_if_needed()
        box=canvas.bounding_box()
        p.mouse.click(box['x']+.32*box['width'],box['y']+.24*box['height'])
        p.click('#step')
        moved=p.evaluate('history[0].packets')
        assert moved!=[3,0],moved
        p.click('#reset')
        p.click('#play')
        p.clock.run_for(18000)
        assert p.evaluate('s.food===1 && s.t===48 && !playing')
        p.click('#new')
        assert p.evaluate('index===1 && s.t===0 && document.documentElement.scrollWidth<=innerWidth')
        assert not errors,errors
        print(width,'tap changed first packets to',moved)
        p.close()
    browser.close()

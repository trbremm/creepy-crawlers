"""Exercise the browser, downloaded board and real deployment worker without a device."""
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import threading
from unittest.mock import patch

from playwright.sync_api import sync_playwright, expect
from pandora.server import build_server
from sphero.hardware import emit, worker, motor_pair
from volumes.artifacts import verify, read


def check(browser, server, path, width):
    p=browser.new_page(viewport={"width":width,"height":870},reduced_motion="reduce")
    errors=[]
    p.on("pageerror",lambda e: errors.append(str(e)))
    p.set_default_timeout(6000)
    p.goto("http://"+server.host)
    p.click("a[href='/bolt']")
    p.wait_for_selector("#save:enabled")
    assert p.evaluate("document.documentElement.scrollWidth <= innerWidth")
    p.select_option('#goal','return')
    p.select_option('#period','8')
    p.locator('#power').fill('18')
    p.locator('#distance').fill('20')
    p.wait_for_selector('#save:enabled')
    assert p.inner_text('#motors')=='18 / 18'
    p.locator('#sense').fill('21')
    assert p.inner_text('#memory')=='Reverse'
    for _ in range(7):
        p.click('#step')
    assert p.inner_text('#motors')=='-18 / -18'
    p.locator('#sense').fill('-1')
    assert p.inner_text('#memory')=='Stopped'
    p.click('#reset')
    assert p.inner_text('#memory')=='Forward'
    with p.expect_download() as downloaded:
        p.click('#save')
    artifact=Path(downloaded.value.path())
    verify(read(artifact))
    p.click('#watch')
    expect(p.locator('#source')).to_contain_text('waiting')
    with patch.dict(os.environ,BOLT_ROBOT_ARTIFACT=str(artifact)), worker('pandora/bolt-controller.mjs','deploy') as step, path.open('x') as out:
        emit(out,dict(event='session',mode='deploy',address='private'))
        for i in range(10):
            sample=dict(position=[0 if i==0 else .21 if i<9 else -.01,0],t=i/10)
            request=step(sample,i)
            emit(out,dict(event='sample',frame=i,sample=sample))
            emit(out,dict(event='command',frame=i,requested=request,applied=motor_pair(request,10),elapsed=.02))
            if i==8:
                expect(p.locator('#motors')).to_have_text('-18 / -18')
                assert '-10 / -10' in p.inner_text('#sent')
                assert 'matches preview' in p.inner_text('#observed')
        emit(out,dict(event='stop'))
    expect(p.locator('#source')).to_contain_text('ended')
    assert p.inner_text('#memory')=='Stopped'
    p.locator('#scrub').fill('0')
    assert p.inner_text('#motors')=='18 / 18'
    p.click('#follow')
    expect(p.locator('#memory')).to_have_text('Stopped')
    with path.open('w') as out:
        emit(out,dict(event="session",mode="pulse",sensors=["locator"],address="private"))
        emit(out,dict(event="power",state="OK",voltage=3.9,charger="NOT_CHARGING",allowed=True))
        for i in range(4):
            emit(out,dict(event="sample",frame=i,host_t=i/10,raw={"attitude":{"pitch":1}},
                          sample=dict(position=[i/1000,0],velocity=[.01,0],t=i/10)))
        emit(out,dict(event="finished"))
    expect(p.locator('#condition')).to_contain_text('3.90 V')
    expect(p.locator('#position')).to_have_text('3.000 mm')
    p.locator('#scrub').fill('0')
    expect(p.locator('#position')).to_have_text('0.000 mm')
    p.click('#follow')
    expect(p.locator('#position')).to_have_text('3.000 mm')
    with path.open('w') as out:
        emit(out,dict(event="session",mode="deploy",sensors=["locator"]))
        emit(out,dict(event="power",state="OK",charger="CHARGING",allowed=False))
        emit(out,dict(event="failure",error="RuntimeError"))
    expect(p.locator('#condition')).to_contain_text('CHARGING')
    expect(p.locator('#source')).to_contain_text('failed')
    assert p.evaluate("document.documentElement.scrollWidth <= innerWidth")
    p.click('#preview')
    p.wait_for_selector('#save:enabled')
    p.click('#pause')
    expect(p.locator('#frame')).not_to_contain_text('Frame 0 ')
    p.click('#pause')
    assert not errors,errors
    print(width,'preview, download, worker, trace, replay passed')
    p.close()
    path.unlink()


if __name__=='__main__':
    with TemporaryDirectory() as d,sync_playwright() as pw:
        path=Path(d)/'test.jsonl'
        with build_server({},trace=path) as server:
            threading.Thread(target=server.serve_forever,daemon=True).start()
            browser=pw.chromium.launch(channel='chrome',headless=True)
            try:
                for width in (1280,390):
                    check(browser,server,path,width)
            finally:
                browser.close()
                server.shutdown()

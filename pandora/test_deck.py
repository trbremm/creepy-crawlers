"""Offline T1 catalogue, including the actual web app with a fake transport."""
from tempfile import TemporaryDirectory
from pathlib import Path
import threading,time,unittest,os
from unittest.mock import patch
from .remote import Remote
from .server import build_server
from .bolt_catalogue import branch,Scope,BRAINS
from .roam import write_state
from .seam_births import worker


class Deck(unittest.TestCase):
    def test_transport(self):
        from sphero import roam as robot
        from unittest.mock import MagicMock
        from .roam import rows,SOURCE
        data=rows(SOURCE)
        clock=[100.]
        def frame():
            clock[0]+=.1
            return clock[0],data[2]['raw'],[]
        with TemporaryDirectory() as tmp,patch.object(robot,'time') as timer,patch.object(robot,'infrared',return_value=None):
            timer.monotonic.side_effect=lambda:clock[0]
            for key in list(BRAINS)[1:]:
                r=Remote()
                toy=MagicMock()
                core,b,parent,folder=branch(key,Path(tmp))
                folder.mkdir()
                end=clock[0]+2
                with robot.brain(core=core) as call:
                    call(dict(board=b,saved=None),10)
                    robot.explore(toy,frame,call,data[1],robot.Queue(),folder,b,parent,
                                  lambda *args:clock[0]<end,r.senses,r.observe)
                self.assertIn('rings',r.scope.levels)
                self.assertEqual(toy.drive_control.method_calls[-1][0],'roll_stop')
                self.assertTrue(toy.drive_control.roll_start.called)
                self.assertIsNotNone(branch(key,Path(tmp))[2]['state'])

    def test_select(self):
        r=Remote()
        with self.assertRaises(ValueError):r.request(dict(op='start',ticket=r.ticket,brain='../other'))
        self.assertFalse(r.active)
        s=Scope()
        for i in range(600):
            s.observe(dict(t=i/10,velocity=[.1,0],ports={'velocity':[.1,0]}))
        self.assertLessEqual(len(s.path),480)
        self.assertEqual(s.path[-1],[599.,0.])

    def test_memory(self):
        with TemporaryDirectory() as tmp:
            for key in list(BRAINS)[1:]:
                root=Path(tmp)
                core,b,parent,d=branch(key,root)
                self.assertIsNone(parent['state'])
                seq=[dict(t=i*.1,ports={'velocity':[0,0]},light=23,velocity=[0,0]) for i in range(10)]
                with worker(core) as run:
                    a=run(b,None,seq)
                    d.mkdir()
                    write_state(d/'window-01.json',b,a['state'],parent['checksum'])
                    other=branch(key,root)[2]
                    self.assertIsNotNone(other['state'])
                    run(b,other['state'],seq)

    def test_browser(self):
        from playwright.sync_api import sync_playwright,expect
        def fake(folder,live,senses,*,profile,observer):
            for i in range(1000):
                if not live('open',i*.005):break
                senses(dict(t=i/10,light=17,velocity=[.05,0],ports={'velocity':[.05,0]}))
                time.sleep(.045)
        with build_server({}) as server,patch('sphero.roam.run',fake),sync_playwright() as pw:
            server.remote=Remote()
            threading.Thread(target=server.serve_forever,daemon=True).start()
            browser=pw.chromium.launch(channel='chrome',headless=True)
            try:
                for width in (390,1280):
                    page=browser.new_page(viewport=dict(width=width,height=870))
                    errors=[]
                    page.on('pageerror',lambda e: errors.append(str(e)))
                    page.set_default_timeout(5000)
                    page.goto('http://'+server.host+'/bolt#t1')
                    expect(page.locator('#pilot')).to_be_visible()
                    expect(page.locator('#example')).to_be_visible()
                    if width==390:
                        expect(page.locator('#traceTitle')).to_contain_text('Replay')
                        page.click('#playTrace')
                        page.wait_for_timeout(380)
                        self.assertLess(float(page.input_value('#traceTime')),30)
                        page.locator('#traceTime').fill('151')
                    page.click('#brain-aster')
                    expect(page.locator('#brain-aster')).to_have_attribute('aria-pressed','true')
                    expect(page.locator('#sense-gyro')).to_be_enabled()
                    page.click('#brain-pair')
                    expect(page.locator('#sense-gyro')).to_be_disabled()
                    page.click('#brain-soft')
                    page.click('#sense-light')
                    expect(page.locator('#sense-light')).to_have_attribute('aria-pressed','false')
                    page.click('#restoreAll')
                    expect(page.locator('#sense-light')).to_have_attribute('aria-pressed','true')
                    if os.getenv('DECK_SHOTS'):page.screenshot(path=f'deck-{width}.png',full_page=True)
                    page.click('#goT1')
                    expect(page.locator('#runState')).to_have_text('Brain on')
                    expect(page.locator('#sense-light output')).to_have_text('17 lx')
                    self.assertEqual(server.remote.brain,'soft')
                    self.assertTrue(page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
                    page.click('#haltT1')
                    expect(page.locator('#goT1')).to_be_enabled()
                    page.click('#preview')
                    expect(page.locator('#stage')).to_be_visible()
                    page.click('#physical')
                    expect(page.locator('#pilot')).to_be_visible()
                    self.assertEqual(errors,[])
                    page.close()
            finally:
                browser.close()
                server.shutdown()


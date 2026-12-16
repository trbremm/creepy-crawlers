import unittest,time,threading
from unittest.mock import patch
from .remote import Remote
from .server import build_server


def fake_run(folder,live,senses,**options):
    senses(dict(ports={'velocity':[0,0]}))
    while live('open',1.45):time.sleep(.02)


class TestRemote(unittest.TestCase):
    def test_sensory_cuts(self):
        from .senses import mask,GROUPS
        r=Remote()
        raw=dict(light=11,velocity=[1,2],acceleration=[2,3],ports={
            port:[1] for _,ports in GROUPS.values() for port in ports})
        with self.assertRaises(ValueError):r.request(dict(op='sense',key='motor',on=False))
        r.request(dict(op='sense',key='all'))
        muted=mask(raw,r.senses(raw),7)
        self.assertEqual(muted,dict(light=7,velocity=[0,0],acceleration=[0,0],ports={},muteRings=True))
        r.request(dict(op='sense',key='north',on=True))
        self.assertEqual(mask(raw,r.senses(raw))['ports'],{'north':[1]})
        r.request(dict(op='sense',key='reset'))
        self.assertIs(mask(raw,r.senses(raw)),raw)

    def test_live_ear(self):
        from .remote import Gesture
        from sphero.roam import brain
        from pandora.roam import ROOT,rows
        frames=rows(ROOT/'frankenbolt-roam/odometry-check.jsonl')[2:]
        for offset,expected in [(0,None),(.25,'Volume ear · thump')]:
            gesture=Gesture()
            with brain(ear=True) as listen:
                listen(None,5)
                for i,row in enumerate(frames):
                    t=row['host_t']-frames[0]['host_t']
                    raw=row['raw']
                    a=raw['accelerometer']
                    if i==13:raw=dict(raw,accelerometer=dict(a,z=a['z']+offset))
                    heard=listen(dict(t=t,**raw['accelerometer']))['hit']
                    mode=gesture.update(raw,[],heard,t>=1)
            self.assertEqual(gesture.detected,expected)
            self.assertEqual(mode,'done' if expected else 'tap')

    def test_gesture(self):
        from .remote import Gesture
        from pandora.roam import ROOT,rows
        quiet=rows(ROOT/'frankenbolt-roam/odometry-check.jsonl')[2:]
        raw=quiet[-1]['raw']
        for channel in ('late','gyro','accel','velocity'):
            g=Gesture()
            for x in quiet:g.update(x['raw'],[])
            self.assertTrue(g.ready)
            self.assertIsNone(g.detected)
            if channel=='late':
                g.update(dict(raw,gyroscope=dict(x=6,y=0,z=0)),[])
                self.assertEqual(g.quiet,0)
                g.update(raw,[dict(event='collision_detected')])
                self.assertEqual(g.detected,'Tap')
            elif channel=='gyro':g.update(dict(raw,gyroscope=dict(x=11,y=0,z=0)),[])
            elif channel=='accel':g.update(dict(raw,accelerometer=dict(x=.2,y=0,z=1)),[])
            else:g.update(dict(raw,velocity=dict(x=3,y=0)),[])
            self.assertIsNotNone(g.detected)
            for x in quiet[:7]:self.assertEqual(g.update(x['raw'],[]),'detected')
            for x in quiet[7:]:mode=g.update(x['raw'],[])
            self.assertEqual(mode,'done')

    def test_expiry(self):
        r=Remote()
        with self.assertRaises(ValueError):r.request(dict(op='check',ticket=r.ticket))
        with patch('sphero.roam.run',fake_run):
            old=r.ticket
            active=r.request(dict(op='start',ticket=old))
            self.assertNotIn('lease',r.snapshot())
            with self.assertRaises(ValueError):r.request(dict(op='start',ticket=r.ticket))
            expiry=r.until
            r.request(dict(op='pulse',lease='other'))
            self.assertEqual(expiry,r.until)
            r.until=0
            r.request(dict(op='pulse',lease=active['lease']))
            time.sleep(.15)
            self.assertFalse(r.active)
            with self.assertRaises(ValueError):r.request(dict(op='start',ticket=old))

    def test_page(self):
        from playwright.sync_api import sync_playwright,expect
        with build_server({}) as server,patch('sphero.roam.run',fake_run),sync_playwright() as pw:
            server.remote=Remote()
            threading.Thread(target=server.serve_forever,daemon=True).start()
            browser=pw.chromium.launch(channel='chrome',headless=True)
            try:
                for width in (390,1280):
                    page=browser.new_page(viewport=dict(width=width,height=780))
                    page.goto('http://'+server.host)
                    go=page.locator('#goT1')
                    expect(go).to_have_text('Start')
                    page.click('#senses summary')
                    page.click('#sense-north')
                    expect(page.locator('#sense-north')).to_have_attribute('aria-pressed','false')
                    go.click()
                    expect(page.locator('#distance')).to_have_text('145 cm')
                    expect(page.locator('#runState')).to_have_text('Brain on')
                    page.click('#cutAll')
                    expect(page.locator('#senseCount')).to_have_text('0 / 12 on')
                    page.click('#sense-odometry')
                    expect(page.locator('#senseCount')).to_have_text('1 / 12 on')
                    page.click('#restoreAll')
                    expect(page.locator('#senseCount')).to_have_text('12 / 12 on')
                    page.wait_for_timeout(2100)
                    self.assertTrue(server.remote.active)
                    self.assertTrue(page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
                    page.locator('#haltT1').click()
                    expect(go).to_be_enabled()
                    self.assertFalse(server.remote.active)
                    page.close()
            finally:
                browser.close()
                server.shutdown()


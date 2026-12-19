from pathlib import Path
from playwright.sync_api import sync_playwright
import hashlib,sys
from urllib.parse import urlparse,unquote

root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel='msedge' if sys.platform=='win32' else None)
    for width in [390,1280]:
        p=browser.new_page(viewport=dict(width=width,height=890),reduced_motion="reduce")
        errors=[]
        p.on("pageerror",lambda e: errors.append(str(e)))
        p.goto((root/'timeline/index.html').as_uri())
        p.wait_for_timeout(500)
        print(width,errors,flush=True)
        stamps=p.evaluate('stops.map(row=>row[0])')
        assert stamps==sorted(set(stamps))
        assert stamps[0]=='2026-11-30'
        assert p.evaluate("stops.every(([stamp],i)=>document.querySelectorAll('#dates button')[i].getAttribute('aria-label').includes(stamp.slice(0,4)))")
        assert p.evaluate("stops.every(([,id])=>cavePlates[id]?.svg.includes('<svg'))")
        assert p.evaluate("new Set(stops.map(([,id])=>cavePlates[id].svg)).size===stops.length")
        p.evaluate("select(2);select(4);select(0)")
        p.wait_for_function("rock.dataset.scene==='0'")
        count=p.locator('#dates button').count()
        assert count>=20
        seen=set()
        for i in range(count):
            p.locator('#dates button').nth(i).click()
            assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
            p.wait_for_function("rock.dataset.scene===String(day)")
            seen.add(hashlib.sha256(p.evaluate("rock.toDataURL()").encode()).hexdigest())
            for link in p.locator('#visit,#source,#related a').all():
                u=urlparse(link.get_attribute('href'))
                dest=root/'timeline'/unquote(u.path)
                if dest.is_dir():dest=dest/'index.html'
                assert dest.exists(),dest
                assert not u.fragment or ('id="'+u.fragment+'"') in dest.read_text(encoding="utf8"),(dest,u.fragment)
        assert len(seen)==count
        p.locator('#dates button').last.press('Home')
        assert p.url.endswith('#2026-11-30')
        p.locator('#next').click()
        assert p.url.endswith('#2026-12-01')
        p.locator('#prev').click()
        p.locator('#index summary').click()
        p.locator('#find').fill('no such milestone')
        assert p.locator('#empty').is_visible()
        p.locator('#find').fill('Pandora')
        assert p.locator('#entries button:visible').count()>=1
        p.locator('#find').fill('spider')
        p.locator('#entries button:visible').first.click()
        assert p.url.endswith('#2026-12-09')
        p.goto(p.url.split('#')[0]+'#12')
        p.wait_for_timeout(180)
        assert p.url.endswith('#2026-12-12')
        p.reload()
        assert p.locator('time').get_attribute('datetime')=='2026-12-12'
        before=p.evaluate('moth.x')
        p.locator('canvas').press('ArrowLeft')
        assert p.evaluate('moth.x')<before
        p.locator('#still').click()
        p.locator('canvas').click(position=dict(x=45,y=90))
        p.wait_for_timeout(350)
        assert p.evaluate('moth.x')<before-.1
        assert not errors,errors
        print(width,count,'paintings and destinations OK')
        p.close()
    browser.close()

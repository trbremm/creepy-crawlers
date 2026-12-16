"""Check the self-contained page, including its response to four incomplete words."""
from pathlib import Path
import json
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
url = (root/'docs/frankenbolt/compiled.html').as_uri()
saved = json.loads((root/'sphero/results/phase_orientation.json').read_text(encoding='utf-8'))['live']


def exercise(browser, width):
    p = browser.new_page(viewport={'width':width,'height':850},reduced_motion='reduce')
    errors = []
    p.on('pageerror', lambda e: errors.append(str(e)))
    p.goto(url)
    assert not errors, errors
    assert p.evaluate("!Franken.World && world instanceof CompiledTwin && document.documentElement.scrollWidth<=innerWidth")
    if width>800:
        # Keep the original rigid-floor comparison. Test live rolling separately.
        active=p.evaluate("while(r.t<32)tick(); r.x")
        p.evaluate("restart(false,false,null)")
        records = p.evaluate('''() => {
            const results=[r];
            while(r.t<132){tick();results.push(r)}
            return results;
        }''')
        assert abs(active-records[32]['x'])>1e-6
        for a,b in zip(records,saved,strict=True):
            for k in ('x','velocity'):
                assert abs(a.pop(k)-b[k])<1e-10
            a.pop('word')
            assert not a.pop('parked')
            assert a=={k:v for k,v in b.items() if k not in ('x','velocity')}, (a,b)
    p.evaluate('restart(false)')
    p.click('[data-word=stop]')
    assert p.evaluate('r.parked && r.word==="stop"')
    p.click('[data-n="12"]')
    p.evaluate('while(r.t<8) tick()')
    assert p.evaluate('r.pred && !r.drive && r.parked')
    for word in ('again','me'):
        p.click(f'[data-word={word}]')
        assert p.evaluate('word=>r.parked && r.word===word',word)
    p.evaluate('while(r.t<24) tick()')
    p.click('#step')
    assert p.evaluate('r.edit.to===6 && r.parked && r.packet.id==="B"')
    p.click('[data-word=here]')
    assert p.evaluate('!r.parked && r.word==="here"')
    p.evaluate('while(r.t<36) tick()')
    assert p.evaluate('r.beat && r.pred && r.drive===.72')
    p.click('#skip')
    p.evaluate('while(r.t<48) tick()')
    assert p.evaluate('!r.beat && r.surprise && r.drive===.72')
    p.click('#restart')
    p.click('#pause')
    assert p.evaluate('r.n===4 && !r.parked && lamp.auto')
    p.click('#shift')
    p.click('#pause')
    p.evaluate('while(r.t<38) tick()')
    p.click('[data-word=stop]')
    p.evaluate('while(r.t<49) tick()')
    assert p.evaluate("r.parked && r.packet.id==='A' && r.packet.phase===1 && r.edit.join.path[0]==='D'")
    p.evaluate('while(r.t<56) tick()')
    p.click('[data-word=here]')
    assert p.evaluate('''() => {
        const pushes=[];
        while(r.t<85){tick();if(r.drive)pushes.push(r.t)}
        return pushes;
    }''') == [60,72,84]
    assert not errors, errors
    print(width, 'passed')
    p.close()


if __name__ == '__main__':
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel='chrome',headless=True)
        for width in (1280,390):
            exercise(browser,width)
        browser.close()

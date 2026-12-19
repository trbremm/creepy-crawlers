"""Run python -m argiope.inward_trial [seeds...]. All selection remains on the page."""
import json
import sys
from .quill_trial import PAGE, HOOK, sync_playwright

MONITOR = HOOK.replace('  return {start,', '''  renderQuill();
  const grown=AG.map(a=>a.c.mem.quill?.extension?.state).filter(Boolean);
  const growth=grown.map(s=>({age:s.tick,n:s.births.length,
    joins:Object.values(s.lanes).filter(l=>l.on.slice(0,7).every(Boolean)).length,
    deeper:s.births.filter(b=>b[2]>=7).length}));
  return {growth,start,''')
ANCHOR="resize(); makePaper(); newLook(); setType('insect');"


def run(seeds):
    text=PAGE.read_text(encoding="utf8")
    assert text.count(ANCHOR)==1
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel="chrome")
        for seed in seeds:
            start=None
            for mode in ('quill','edge','center','cut'):
                page=browser.new_page()
                page.route('http://**/*',lambda r:r.abort())
                page.route('https://**/*',lambda r:r.abort())
                page.route(PAGE.as_uri(),lambda r:r.fulfill(
                    body=text.replace(ANCHOR,MONITOR+ANCHOR),content_type="text/html; charset=utf-8"))
                errors=[]
                page.on("pageerror",lambda e:errors.append(str(e)))
                page.add_init_script(f"""let seed={seed};
                  Math.random=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
                  window.requestAnimationFrame=()=>0;""")
                page.goto(PAGE.as_uri())
                assert not errors,errors
                if mode=='cut':
                    page.evaluate('''()=>{window.Inward=class extends window.Inward {
                      constructor(origin){super(origin,true)}
                    }}''')
                page.evaluate('id=>document.getElementById(id).click()', 'edge' if mode=='cut' else mode)
                result=page.evaluate('()=>trial(false)')
                assert not errors,errors
                initial=result.pop('start')
                assert len(initial)==8 and (start is None or start==initial)
                start=initial
                if mode!='quill':
                    assert result['growth'] and all(g['n']==min(12,g['age']//12) for g in result['growth'])
                scores={k:v for k,v in result.items() if k!='growth'}
                if mode=='quill':
                    baseline=scores
                if mode=='cut':
                    assert scores==baseline
                print(json.dumps(dict(seed=seed,mode=mode,**result)),flush=True)
                page.close()
        browser.close()


if __name__=='__main__':
    run(list(map(int,sys.argv[1:])) or [11,23,37])

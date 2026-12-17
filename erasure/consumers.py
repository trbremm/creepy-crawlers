"""Exercise delivered controls and inspect their live inputs. No controller stubs."""
import json
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
# Observe the instances created by the pages. Do not feed anything back.
OBSERVE = """
Object.defineProperty(window, 'makeLampFlight', {
  set(factory) { this.factory = (...args) => window.flight = factory(...args) },
  get() { return this.factory }
});
Object.defineProperty(window, 'DecideBrain', {
  set(api) {
    const original = api.Brain.prototype.latch;
    api.Brain.prototype.latch = function(level) {
      window.activeBrain = this;
      return original.call(this, level);
    };
    this.api = api;
  },
  get() { return this.api }
});
"""


def meadow(page):
    page.goto((ROOT/"docs/decide/index.html").as_uri())
    page.wait_for_function("window.activeBrain && activeBrain.bt > 3")
    initial = page.evaluate("activeBrain.latchKind")
    assert page.get_attribute("[data-l].on", "data-l") == initial
    page.click("#pause")
    assert initial == "feedback"
    rows = []
    for arm in ("dial", "hand"):
        page.click(f'[data-a="{arm}"]')
        for seed in range(1, 4):
            page.click(f'[data-s="{seed}"]')
            page.click("#one")
            result = page.evaluate("""() => {
              const b=activeBrain;
              const ticks=b.bt;
              if (ticks!==1 || b.bit || !b.feedback) throw Error('Wrong active memory');
              const cut=new DecideBrain.Brain(DECIDE_PARTS,2,'dial','feedback','chain');
              cut.feedback.step=()=>[[0,0]];
              if(cut.latch(.99)!==0) throw Error('Comparator bypassed');
              const f=[.05,.75,.751,.45,.15,.149,.45];
              const responses=f.map(v=>Array.from({length:300},()=>b.latch(v)).at(-1));
              return {kind:b.latchKind, arm:b.arm, ticks, responses};
            }""")
            assert result["arm"] == arm and result["kind"] == "feedback", result
            assert [v>.5 for v in result["responses"]] == [False,False,True,True,True,False,False], result
            rows.append(dict(seed=seed, **result))
    return dict(default=initial, probes=rows)


def flight(page, source):
    page.goto((ROOT/source).as_uri())
    page.wait_for_function("window.flight && flight.ms>0")
    page.click("#pause")
    assert page.evaluate("typeof RhythmFlight.makePilot.urge === 'function'")
    rows = []
    for mode in ("A", "B"):
        page.click(f'[data-mode="{mode}"]')
        for hungry in (True, False, True):
            page.set_checked("#hungry", hungry)
            row = page.evaluate("""() => {
              const w=flight;
              w.launch();
              const start=w.fly.p.slice();
              let distance=0, cue=0, early=[];
              for(let i=0; i<2000 && !w.end; i++) {
                w.step();
                distance=Math.max(distance,Math.hypot(w.fly.p[0]-start[0],w.fly.p[1]-start[1]));
                cue=Math.max(w.strength,cue);
                if(i<200 && i%10===0) early.push(w.strength);
              }
              return {mode:w.mode,hungry:w.hunger,ms:w.ms,caught:w.caught,distance,cue,early};
            }""")
            assert row["mode"] == mode and row["hungry"] == int(hungry), row
            assert row["cue"]>.1, row
            if hungry:
                assert row["caught"] == "AB".index(mode), row
            else:
                assert row["caught"] == -1 and row["distance"]<.06 and row["ms"]==2000, row
            rows.append(row)
        assert rows[-1] == rows[-3], "restart drift"
        assert rows[-1]["early"] == rows[-2]["early"], "initial evidence changed"
    page.set_checked("#hungry", False)
    page.evaluate("flight.launch(); for(let i=0;i<600;i++) flight.step()")
    assert page.evaluate("flight.caught === -1 && flight.strength > .1")
    page.set_checked("#hungry", True)
    page.evaluate("for(let i=0;i<2000 && !flight.end;i++) flight.step()")
    assert page.evaluate("flight.caught === 1 && flight.ms>600")
    for row in rows:
        del row["early"]
    return rows


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="msedge" if sys.platform=="win32" else None)
        page = browser.new_page(viewport={"width":1200,"height":920})
        page.set_default_timeout(10000)
        page.add_init_script(OBSERVE)
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        report = dict(meadow=meadow(page))
        for name in ("docs/fly/rhythm.html", "rationality/morning.html"):
            report[name] = flight(page, name)
        assert not errors, errors
        print(json.dumps(report, indent=2))
        browser.close()

"""Exercise delivered controls and inspect their live inputs. No controller stubs."""
import json
import math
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
              b.C = {...b.C, LATCH_ON:NaN, LATCH_OFF:NaN};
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
        delta = max(abs(a-b) for a,b in zip(rows[-1]["early"], rows[-2]["early"]))
        # Closed-loop paths can diverge at roundoff scale. Require agreement
        # to eight double-precision ulps of the largest sample, then replay
        # exactly the same real cue at rest under both hunger settings.
        assert delta <= 8 * math.ulp(max(rows[-1]["early"])), delta
        rows[-2]["early_delta"] = delta
    page.set_checked("#hungry", False)
    page.evaluate("flight.launch(); for(let i=0;i<600;i++) flight.step()")
    assert page.evaluate("flight.caught === -1 && flight.strength > .1")
    matched = page.evaluate("""() => [0,1].map(hunger => {
      const pilot = RhythmFlight.makePilot();
      const command = pilot({hunger,cue:flight.cue,flow:[0,0],height:.2,dt:.001});
      return Math.hypot(...command.slice(0,2));
    })""")
    assert matched[0] < .001 and matched[1] > .01, matched
    page.set_checked("#hungry", True)
    page.evaluate("for(let i=0;i<2000 && !flight.end;i++) flight.step()")
    assert page.evaluate("flight.caught === 1 && flight.ms>600")
    for row in rows:
        del row["early"]
    for button, delta in (("lift", .02), ("lower", -.02)):
        start = page.evaluate("flight.launch(); flight.fly.p[2]")
        page.click("#" + button)
        assert page.locator("#height").inner_text() == f"Height {(start + delta)*100:.1f} cm"
        assert abs(page.evaluate("flight.fly.p[2]") - start - delta) < 1e-10
    controls = page.evaluate("""(api => {
      const pilot = api.makePilot, rows = [];
      try {
        for (const cut of ['none','steering','climb']) {
          api.makePilot = () => {
            const run = pilot();
            return input => {
              const [x,y,z] = run(input);
              return cut==='steering' ? [0,0,z] : cut==='climb' ? [x,y,0] : [x,y,z];
            };
          };
          for (const [mode,dz] of [['A',0],['B',0],['dark',-.02],['dark',.02]]) {
            const w = makeLampFlight();
            w.mode = mode;
            w.fly.p[2] += dz;
            const heights = [];
            while (w.ms<2000 && !w.end) {
              w.step();
              if ([100,500,1000,2000].includes(w.ms)) heights.push(+w.fly.p[2].toFixed(6));
            }
            rows.push({cut,mode,dz,ms:w.ms,caught:w.caught,heights});
          }
        }
      } finally { api.makePilot = pilot; }
      return rows;
    })(window.RhythmFlight)""")
    for row in controls:
        if row["dz"]:
            assert row["ms"] == 2000, row
            error = abs(row["heights"][-1] - .2)
            assert (error > .015 if row["cut"] == "climb" else error < .005), row
        else:
            expected = -1 if row["cut"] == "steering" else "AB".index(row["mode"])
            assert row["caught"] == expected, row
    return dict(pursuit=rows, controls=controls, matched=matched)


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
        assert report["docs/fly/rhythm.html"] == report["rationality/morning.html"]
        assert not errors, errors
        print(json.dumps(report, indent=2))
        browser.close()

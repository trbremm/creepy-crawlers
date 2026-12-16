"""Matched material probes on the offline pages. Run with python -m hyper_shelf.check_more."""
from playwright.sync_api import sync_playwright
from .check_pages import SITE


def ear(page):
    page.goto((SITE / "volume/colonies.html").as_uri())
    # Scale the drive, keeping the same nodes, words, packet support and readout.
    rows = page.evaluate("""() => {
      const results=[];
      for(const seed of [0,73517,90137]){
        for(const multiplier of [0,10,2.5,1]){
          let state=seed, errors=0, sample;
          grow();
          const material={sites:(...args)=>HyperBench.sites(...args).map(d=>d*multiplier)};
          const n=seed?512:80;
          for(let i=0;i<n;i++){
            state=(Math.imul(state,1664525)+1013904223)>>>0;
            const w=[[1,-1],[-1,-1],[-1,1],[1,1]][seed?state>>>30:i%4];
            const out=signal(net,w,{points:fields,amp:[1,1]},{material});
            if(i===2)sample=out[winner.read[1].t];
            if(winner.read.some(({t,sign},j)=>quantize(out[t])*sign!==w[j]))errors++;
          }
          results.push({seed,multiplier,errors,sample});
        }
      }
      return results;
    }""")
    for row in rows:
        print("ear", row)
        if row["multiplier"] in (0,1):
            assert row["errors"] == 0
    assert rows[0]["sample"] != rows[3]["sample"] and rows[1]["errors"] == 59


def light(page):
    page.goto((SITE / "volume/genome.html").as_uri())
    for period in (4,8):
        page.select_option("#period", str(period))
        page.click("#burst")
        result = page.evaluate("[patch.flashes,patch.seen]")
        print("lamp",period,result)
        assert result[0]==8 and (result[1]==8 if period==8 else result[1]<8)


def host(page):
    page.goto((SITE / "volume/organ-lab.html").as_uri())
    rows = page.evaluate("""() => [0,100,1].map(scale=>[1,12,60].flatMap(id=>
      [true,false].map(keep=>{
        const a=hatch(id,{point:(c,x)=>scale*HyperBench.point(c,x)});
        while(a.trace.length<40 && a.pulses.filter(Boolean).length<2)a.step();
        a.swap(keep);
        while(a.trace.length<40)a.step();
        return a.pose.food;
      })))""")
    print("host", rows)
    assert rows[0]==rows[2] and rows[0]!=rows[1]


def light_fields(page):
    page.goto((SITE / "energy/rings.html").as_uri())
    before = page.inner_text("#meter")
    page.click("#hold")
    assert page.inner_text("#meter") != before
    page.goto((SITE / "volume/windows.html").as_uri())
    exact = page.inner_text("#result")
    before = page.inner_text("#flex")
    page.click("#load")
    after = page.inner_text("#flex")
    print("shutters", before, after)
    assert "yes" in before and "yes" not in after
    assert page.inner_text("#result") == exact


def main():
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel="chrome")
        page=browser.new_page(offline=True,reduced_motion="reduce")
        errors=[]
        page.on("pageerror",lambda e: errors.append(str(e)))
        light_fields(page)
        light(page)
        host(page)
        ear(page)
        assert not errors,errors
        browser.close()


if __name__=="__main__":
    main()

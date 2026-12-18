"""Run from the repository root with Edge and Playwright installed."""
import base64
import hashlib
import subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright

folder = Path("bodygen/results/lamp")
folder.mkdir(exist_ok=True)
original = subprocess.check_output(["git", "show", "e87b86dc:docs/bodygen/facets.js"]).decode()
url = Path("docs/bodygen/index.html").resolve().as_uri()


def check(browser):
    page = browser.new_page(viewport={"width": 390, "height": 844})
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.route("https://**/*", lambda route: route.abort())
    page.goto(url)
    page.set_default_timeout(5000)
    page.click("#pause")
    page.select_option("#drawing", "facets")
    assert page.is_visible("#lamp")
    page.evaluate("""() => {
      performance.now = () => 400;
      BODYGEN_TEST.regrow();
      for (let i=0;i<182;i++) BODYGEN_TEST.tick();
    }""")
    page.evaluate("""src => {
      const current = {...DaVinci};
      eval(src);
      window.originalPortrait = DaVinci.portrait;
      Object.assign(DaVinci,current);
    }""", original)
    def snap():
        return base64.b64decode(page.evaluate("""() => {
          BODYGEN_TEST.paint();
          return document.querySelector('#stage').toDataURL().split(',')[1];
        }"""))
    def angle(n):
        page.locator("#lamp").fill(str(n))
        return snap()

    results = {}
    for animal in ("fish", "pillbug"):
        page.click(f'#who [data-v="{animal}"]')
        page.uncheck("#lit")
        pose = page.evaluate("BODYGEN_TEST.pose")
        baseline = snap()
        page.evaluate("window.latest=DaVinci.portrait; DaVinci.portrait=originalPortrait; void 0")
        assert snap() == baseline
        page.evaluate("DaVinci.portrait=latest; void 0")
        page.check("#lit")
        assert angle(0) == angle(360)
        contrast = []
        for n in (270, 90):
            data = angle(n)
            assert data != baseline
            # Compare opposite sides of the head or the row of back plates.
            contrast.append(page.evaluate("""animal => {
              const ctx = document.querySelector('#stage').getContext('2d');
              const [x,y,w] = animal==='fish' ? [692,286,48] : [150,325,570];
              function mean(top) {
                const pix=ctx.getImageData(x,top,w,12).data;
                let sum=0;
                for(let i=0;i<pix.length;i+=4) sum+=pix[i+1];
                return sum/(12*w);
              }
              return mean(y-23)-mean(y+11);
            }""", animal))
            key = animal+str(n)
            results[key] = hashlib.sha256(data).hexdigest()
            (folder / (key+".png")).write_bytes(data)
        print(animal, 'upper minus lower green', contrast)
        assert contrast[0] > 30 and contrast[1] < -30
        assert results[animal+'270'] != results[animal+'90']
        page.uncheck("#lit")
        assert page.evaluate("BODYGEN_TEST.pose") == pose
        assert page.evaluate("document.getElementById('lamp').disabled")
        assert snap() == baseline
        page.check("#lit")
        assert page.evaluate('document.documentElement.scrollWidth <= 390')
    page.click('#who [data-v="fish"]')
    def feed():
        return page.evaluate("""() => {
          BODYGEN_TEST.regrow();
          for(let i=0;i<800;i++) {
            BODYGEN_TEST.tick();
            if(i%40===0) BODYGEN_TEST.paint();
          }
          return [BODYGEN_TEST.state.ticks,BODYGEN_TEST.state.eaten,...BODYGEN_TEST.pose];
        }""")
    on = feed()
    page.uncheck("#lit")
    assert feed() == on
    assert not errors, errors
    print("800 tick replay", on[:4], results)
    page.close()
    return results

with sync_playwright() as pw:
    def replay():
        browser = pw.chromium.launch(channel="msedge", args=["--disable-gpu"])
        result = check(browser)
        browser.close()
        return result
    assert replay() == replay()

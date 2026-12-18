"""Independent, offline canvas comparison of recorded misses against targets."""
import argparse
import hashlib
import json
from playwright.sync_api import sync_playwright
from pandora.escher_requests import HOME, ROOT
from pandora.escher_school import dump


def audit(folder):
    cache = {}
    evidence = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="msedge")
        page = browser.new_page(offline=True,reduced_motion="reduce")
        page.goto((ROOT/"docs/escher/index.html").as_uri())

        def render(text):
            if text not in cache:
                page.fill("#request",text)
                page.evaluate("document.getElementById('say').requestSubmit()")
                reply = page.inner_text("#response")
                if not reply.startswith("Sketch"):
                    cache[text] = None
                else:
                    data = page.locator('#paper').evaluate("c=>c.toDataURL()")
                    cache[text] = hashlib.sha256(data.encode()).hexdigest()
            return cache[text]

        for stem in ('pilot','confirmation'):
            for r in json.loads((folder/(stem+'.json')).read_bytes()):
                misses = []
                for item in r['errors']:
                    expected = render(item['expected'])
                    assert expected
                    actual = render(item['actual'])
                    misses.append(dict(request=item['request'],target=expected,output=actual))
                evidence.append(dict(run=stem,seed=r['seed'],change=r['change'],
                                     different=sum(m['output']!=m['target'] for m in misses),
                                     misses=misses))
        browser.close()
    dump(folder/'canvases.json',evidence)
    print([(e['seed'],len(e['misses']),e['different']) for e in evidence])


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--folder',type=type(HOME),default=HOME/'learning/hive')
    audit(parser.parse_args().folder)

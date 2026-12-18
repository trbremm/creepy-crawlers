"""Plot measured response fields. Requires Playwright and local Edge."""
from pathlib import Path
from statistics import mean
from playwright.sync_api import sync_playwright
from .moire import sweep


def plot(result):
    fields = result["fields"]
    n = result["report"]["n"]
    bins = [[] for _ in range(n)]
    for i, row in enumerate(fields):
        bins[(i%n-2*(i//n))%n].append(row[3])
    avg = list(map(mean,bins))
    channels = [[row[k] for row in fields] for k in (0,1,2)]
    channels.append([avg[(i%n-2*(i//n))%n] for i in range(n*n)])
    titles = ["Left pressure", "Right pressure", "Receiver", "Slow fringe"]
    captions = ["7 cycles across", "8 cycles across", "Both walls moving", "Relative phase average"]
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1184" height="492" font-family="Segoe UI, sans-serif" fill="#36291e">',
           '<rect width="1184" height="492" fill="#fff8e9"/>',
           '<text x="33" y="52" font-size="32" font-weight="700">Two pressure patterns meet at a Voronoi junction</text>',
           '<text x="34" y="85" font-size="19">The last panel isolates the interaction by averaging along lines of equal relative phase.</text>']
    for k,data in enumerate(channels):
        x = 34+286*k
        svg.append(f'<text x="{x}" y="128" font-size="21" font-weight="600">{titles[k]}</text>')
        lo,hi = min(data),max(data)
        for i,v in enumerate(data):
            u = (v-lo)/(hi-lo)
            dark = (19,89,87) if k!=1 else (158,64,15)
            rgb = tuple(round(l+(d-l)*u) for l,d in zip((249,232,193),dark))
            svg.append(f'<rect x="{x+i%n*4}" y="{144+i//n*4}" width="4" height="4" fill="rgb{rgb}"/>')
        svg.append(f'<text x="{x}" y="429" font-size="18">{captions[k]}</text>')
    svg.append('<text x="34" y="471" font-size="17">Each panel has its own contrast scale. The slow component has amplitude 0.00549 in receiver units.</text></svg>')
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge")
        page = browser.new_page(viewport={"width":1184,"height":492})
        page.set_content('<body style="margin:0">'+''.join(svg)+'</body>')
        page.screenshot(path=str(Path(__file__).with_name("moire.png")))
        browser.close()


if __name__=="__main__":
    plot(sweep())

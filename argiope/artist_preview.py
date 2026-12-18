"""Collect real library illustrations for visual review. Never write into docs."""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]


def preview(output):
    if output.resolve().is_relative_to((ROOT/'docs').resolve()):
        raise ValueError('Choose a review path outside the site')
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel='msedge' if sys.platform=='win32' else None)
        page = browser.new_page(offline=True,viewport=dict(width=1000,height=1000))
        page.goto((ROOT/'docs/argiope/index.html').as_uri())
        page.evaluate("""async () => {
          const images = Array.from(document.querySelectorAll('img[src*="/illustrations/"]'));
          if (!images.length) throw Error('Missing artwork');
          const grid = document.createElement('div');
          grid.style='display:grid;grid-template-columns:repeat(4,240px);gap:8px;width:984px';
          document.body.replaceChildren(grid);
          for (const img of images) {
            img.loading='eager';
            grid.append(img);
            await img.decode();
          }
        }""")
        page.locator('body > div').first.screenshot(path=output)
        browser.close()


if __name__=='__main__':
    preview(Path(sys.argv[1]))

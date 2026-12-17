"""Run the offline drawing garden with #272 live capacity or run its checks."""
import argparse
import torch
from .early_rings import ROOT, founder, drive

PAGE = (ROOT / 'docs/pattern-garden/index.html').as_uri()


def capacities(lines, cut=False, seed=4050):
    """No definition, role, geometry or expected count enters the tissue."""
    if len(lines)>24 or any(not isinstance(s,str) or not 1<=len(s)<=2400 for s in lines):
        raise ValueError('Use one to 24 nonempty sentences.')
    host = founder(seed, 1)
    sizes = []
    for line in lines:
        if line == 'wait':
            drive(host, [None], 672)
        else:
            # One scan per byte. Repeat a brief line up to the 24-byte exposure.
            bits = line.encode('utf8')
            for n in range(24):
                byte = bits[n % len(bits)]
                pair = (byte & 15, byte >> 4)
                drive(host, [None if cut else pair[::-1] if n%2 else pair], 4)
        sizes.append(1+int(host.count.item()))
    return sizes


def live(page):
    page.expose_function('capacityTrace', capacities)
    page.goto(PAGE)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--play',action='store_true')
    args=parser.parse_args()
    torch.set_num_threads(1)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel='msedge',headless=not args.play)
        if args.play:
            page=browser.new_page()
            page.context.set_offline(True)
            live(page)
            page.wait_for_event('close',timeout=0)
        else:
            from oppenheimer.pattern_checks import check
            check(browser)
        browser.close()


if __name__=='__main__':
    main()

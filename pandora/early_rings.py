"""Two Rings input port. Run python -m pandora.early_rings [--play]."""
import argparse
from io import BytesIO
import json
from pathlib import Path
import subprocess

import torch
from .bud_life import anatomy, Unary, births, snapshot
from volumes.reversible_buds import Reversible

ROOT = Path(__file__).resolve().parents[1]


def founder(seed, batch):
    k, f, *_ = anatomy()
    genome = Unary(f)
    length, bend = births(genome)
    i = seed - 4050
    return Reversible(genome, k, f, seed, length[i:i+1, 0].repeat(batch, 0),
                      bend[i:i+1, 0].repeat(batch, 0), ['both']*batch)


@torch.no_grad()
def drive(host, pairs, ticks, alternate=False):
    """Two signed bit lines scan the presented words. Disconnect with None."""
    force = torch.tensor([[[2*((v >> bit) & 1)-1 for v in pair] if pair else [0, 0]
                          for pair in pairs] for bit in range(4)], dtype=torch.float32)
    if alternate:
        force = torch.cat((force, force.flip(2)))
    dose = torch.full((host.B,), .1)
    counts = []
    for t in range(ticks):
        host.wave(force[t % len(force)])
        host.breathe()
        host.learn(dose)
        counts.append(host.count.tolist())
    return list(map(list, zip(*counts)))


def replay(seed, alternate=False):
    # Same XOR, also the swapped pair and a no-signal twin.
    pairs = [(1, 2), (4, 7), (2, 1), (7, 4)]
    stream = pairs + pairs + [None]*4
    h = founder(seed, len(stream))
    a = drive(h, stream, 96, alternate)
    buf = BytesIO()
    snapshot(h, buf, 0)
    buf.seek(0)
    twin = founder(seed, len(stream))
    twin.resume(buf)
    changed = pairs + pairs[1:] + pairs[:1] + [None]*4
    stages = [(changed, 96), ([None]*len(stream), 672), (stream, 96)]
    events = [a]
    for inputs, ticks in stages:
        trace = drive(h, inputs, ticks, alternate)
        if trace != drive(twin, inputs, ticks, alternate):
            raise AssertionError("restart changed allocation")
        events.append(trace)
    for name in ('bend','signal','lengths','when','parents','quiet','retired','x','v'):
        if not torch.equal(getattr(h,name), getattr(twin,name)):
            raise AssertionError(name)
    return dict(seed=seed, alternating=alternate, restart=True, counts=[[row[-1] for row in stage] for stage in events],
                onsets=[next((i+1 for i,n in enumerate(row) if n),None) for row in a],
                area=[sum(sum(stage[j]) for stage in events) for j in range(len(stream))],
                open_ticks=[sum(sum(n>0 for n in stage[j]) for stage in events) for j in range(len(stream))],
                quiet_loss=[next((i+1 for i,n in enumerate(row) if not n),None)
                            for row in events[2]], retired=h.retired.tolist())


def sweep(seed):
    pairs = [(a,b) for a in range(1,16) for b in range(1,16) if a != b]
    traces = []
    for alternate in (False, True):
        h = founder(seed, len(pairs))
        counts = drive(h, pairs, 96, alternate)
        traces.append([next((i+1 for i,n in enumerate(row) if n),0) if row[-1] else 0
                       for row in counts])
    return dict(seed=seed, straight=traces[0], alternating=traces[1])


def play(check):
    from playwright.sync_api import sync_playwright
    host = founder(4050, 1)

    def port(pair, ticks, alternate):
        if ticks not in (24,48,96,672) or type(alternate) is not bool:
            raise ValueError('bad presentation')
        if pair is not None and (len(pair)!=2 or not all(type(v) is int and 1<=v<=15 for v in pair)):
            raise ValueError('bad pair')
        return drive(host, [pair], ticks, alternate)[0]

    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel='msedge', headless=check)
        page = browser.new_page()
        page.expose_function('liveBuds',port)
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.goto((ROOT/'docs/two-rings/index.html').as_uri())
        if not check:
            page.wait_for_event('close', timeout=0)
            return
        def press(button, expected):
            page.click('#'+button)
            page.wait_for_function("!document.querySelector('#store').disabled")
            print(page.inner_text('#buds'),page.inner_text('#reply'),flush=True)
            assert expected in page.inner_text('#reply') and not errors, errors
        page.click('#cycle')
        page.wait_for_function("!document.querySelector('#store').disabled",timeout=90000)
        history = page.inner_text('#sequence')
        print(history,flush=True)
        assert len(history.split('→')) == 9 and not errors
        host = founder(4050, 1)
        page.reload()
        page.uncheck('#alternate')
        page.check('#block')
        press('store','unknown')
        page.uncheck('#block')
        press('store','matches')
        press('wait','matches')
        press('long','unknown')
        page.check('#alternate')
        page.select_option('#a','4')
        page.select_option('#b','7')
        page.select_option('#q','4')
        press('store','matches')
        page.select_option('#q','1')
        assert 'differs' in page.inner_text('#reply')
        browser.close()


def experiment():
    runs = [replay(seed, mode) for seed in range(4050,4053) for mode in (False,True)]
    scans = [sweep(seed) for seed in range(4050,4053)]
    result = subprocess.run(['node', 'oppenheimer/early_rings.cjs'], cwd=ROOT, check=True,
                            text=True, input=json.dumps([scans,runs]),capture_output=True)
    return dict(trials=runs, exposure=scans, functional=json.loads(result.stdout))


if __name__ == '__main__':
    torch.set_num_threads(1)
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--play', action='store_true')
    mode.add_argument('--check', action='store_true')
    args = parser.parse_args()
    if args.play or args.check:
        play(args.check)
    else:
        print(json.dumps(experiment(),separators=(',',':')))

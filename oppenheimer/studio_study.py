"""Run an offline adaptive spacing investigation on the frozen Escher studio."""
import hashlib
import json
from pathlib import Path
import subprocess

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
REV = '0809478b1607365c313b77345326afeb1f5febfc'
MENU = ((1,6), (6,1), (2,5))
PILOT = (.2, 2.4)
FRESH = (.75, 1.65, 3.35, 4.65)


def require(ok, label):
    if not ok:
        raise ValueError(label)


def metrics(gaps):
    require(len(gaps) == 12 and all(type(x) in (float,int) and abs(x) < 1200
                                    for x in gaps), 'invalid gap trace')
    errors = [abs(g-24) for g in gaps]
    return dict(mae=sum(errors)/12, overlap=sum(x < 0 for x in gaps),
                recovery=next((i+1 for i in range(11) if max(errors[i:i+2]) <= 5), None))


def choose(pilot):
    scores = []
    for move in MENU:
        cases = [r for r in pilot if tuple(r['move']) == move]
        require([r['phase'] for r in cases] == list(PILOT), 'pilot phases')
        scores.append(sum(metrics(r['off'])['mae'] for r in cases)/len(cases))
    return MENU[scores.index(max(scores))], scores


def verdict(pilot, confirmations):
    expected = [(m, t) for m in MENU for t in PILOT]
    require([(tuple(r['move']),r['phase']) for r in pilot] == expected, 'pilot panel')
    move, scores = choose(pilot)
    sham = (move[0],move[0])
    require([(tuple(r['move']),r['phase']) for r in confirmations] ==
            [(m,t) for t in FRESH for m in (move,sham)], 'held-out panel')
    gains = []
    for r in pilot + confirmations:
        require(r['on'][0] == r['off'][0], 'unequal start')
        require(r['checked'] == 52 and r['fault'] is True, 'anatomy checks')
        for side in ('on','off'):
            require(metrics(r[side]) == r[side+'_stats'], 'summary mismatch')
    for change, control in zip(confirmations[::2], confirmations[1::2]):
        require(change['prefix'] == control['prefix'], 'unmatched history')
        gains.append([r['off_stats']['mae']-r['on_stats']['mae']
                      for r in (change,control)])

    def decide(values):
        n = sum(x >= 2 for x in values)
        mean = sum(values)/len(values)
        return dict(gain=values, mean=mean, above=n,
                    decision='supported' if n >= 3 and mean >= 2 else 'insufficient')

    return dict(pilot_mae=scores, selected=list(move),
                benefit=decide([a for a,b in gains]),
                beyond_sham=decide([a-b for a,b in gains]))


def review(record):
    require(record['revision'] == REV, 'renderer changed')
    require(record['result'] == verdict(record['pilot'],record['confirmation']),
            'decision mismatch')


def investigate(measure):
    pilot = [measure(m,t) for m in MENU for t in PILOT]
    move, _ = choose(pilot)
    confirmation = [measure(m,t) for t in FRESH for m in (move,(move[0],move[0]))]
    record = dict(revision=REV, pilot=pilot, confirmation=confirmation,
                  result=verdict(pilot,confirmation),
                  limits='Horizontal ink envelopes on one supplied motion. No part visibility or aesthetic verdict.')
    review(record)
    return record


def run():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel='msedge', args=['--disable-gpu'])
        page = browser.new_page()
        page.context.set_offline(True)
        for path in ('style/pyro.js','escher/pupil.js','escher/engine.js'):
            source = subprocess.check_output(
                ['git','--no-lazy-fetch','cat-file','blob',REV+':docs/'+path],cwd=ROOT)
            page.add_script_tag(content=source.decode('utf-8-sig'))
        js = Path(__file__).with_name('studio_probe.js').read_text(encoding='utf8')

        def measure(move, phase):
            r = page.evaluate(js,[*move,phase])
            r['pose_sha256'] = hashlib.sha256(r.pop('poses').encode()).hexdigest()
            return dict(r, move=list(move), phase=phase, on_stats=metrics(r['on']),
                        off_stats=metrics(r['off']))

        result = investigate(measure)
        result['edge'] = browser.version
        browser.close()
        return result


if __name__ == '__main__':
    print(json.dumps(run(), indent=2, allow_nan=False))

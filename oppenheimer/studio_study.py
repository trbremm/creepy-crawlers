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


MOUNTS = (MENU, PILOT, FRESH)
CLOCK = (((.16,.08),(.16,.32),(.16,.04)), (.35,2.8), (1.05,2.15,3.75,5.2))


def choose(pilot, plan=MOUNTS):
    menu, phases, _ = plan
    scores = []
    for move in menu:
        cases = [r for r in pilot if tuple(r['move']) == move]
        require([r['phase'] for r in cases] == list(phases), 'pilot phases')
        scores.append(sum(metrics(r['off'])['mae'] for r in cases)/len(cases))
    return menu[scores.index(max(scores))], scores


def verdict(pilot, confirmations, plan=MOUNTS):
    menu, phases, fresh = plan
    expected = [(m, t) for m in menu for t in phases]
    require([(tuple(r['move']),r['phase']) for r in pilot] == expected, 'pilot panel')
    move, scores = choose(pilot, plan)
    sham = (move[0],move[0])
    require([(tuple(r['move']),r['phase']) for r in confirmations] ==
            [(m,t) for t in fresh for m in (move,sham)], 'held-out panel')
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


def review(record, plan=MOUNTS):
    require(record['revision'] == REV, 'renderer changed')
    require(record['result'] == verdict(record['pilot'],record['confirmation'], plan),
            'decision mismatch')


def investigate(measure, plan=MOUNTS):
    menu, phases, fresh = plan
    pilot = [measure(m,t) for m in menu for t in phases]
    move, _ = choose(pilot, plan)
    confirmation = [measure(m,t) for t in fresh for m in (move,(move[0],move[0]))]
    record = dict(revision=REV, pilot=pilot, confirmation=confirmation,
                  result=verdict(pilot,confirmation,plan),
                  limits='Horizontal ink envelopes on one supplied motion. No part visibility or aesthetic verdict.')
    review(record, plan)
    return record


def next_plan(record):
    review(record)
    return CLOCK if len(set(record['result']['pilot_mae'])) == 1 else None


def verify_poses(record):
    """Two fresh runs can agree even if both drifted from the original poses."""
    name = "studio-clock" if record.get("question") == "clock" else "studio-study"
    saved = json.loads((ROOT / "oppenheimer/results" / (name + ".json")).read_bytes())
    for stage in ("pilot", "confirmation"):
        def poses(data):
            return [(row["move"], row["phase"], row["pose_sha256"]) for row in data[stage]]
        require(poses(record) == poses(saved), f"{name} {stage} pose mismatch")


def fingerprint(record):
    text = json.dumps(record, indent=2, allow_nan=False) + chr(10)
    return hashlib.sha256(text.encode()).hexdigest()


def chain(execute):
    first = execute()
    result = {'mounts': first}
    if next_plan(first) is not None:
        result['clock'] = execute(True, first)
    return result


def run(follow=False, prior=None):
    plan = MOUNTS
    if follow:
        source = ROOT/'oppenheimer/results/studio-study.json'
        if prior is None:
            prior = json.loads(source.read_text())
        plan = next_plan(prior)
        require(plan is not None, 'no tie requiring further investigation')
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel='msedge', args=['--disable-gpu'])
        page = browser.new_page()
        page.context.set_offline(True)
        for path in ('style/pyro.js','escher/pupil.js','escher/engine.js'):
            script = subprocess.check_output(
                ['git','--no-lazy-fetch','cat-file','blob',REV+':docs/'+path],cwd=ROOT)
            page.add_script_tag(content=script.decode('utf-8-sig'))
        js = Path(__file__).with_name('studio_probe.js').read_text(encoding='utf8')

        def measure(move, phase):
            args = [1,1,phase,move[1]] if follow else [*move,phase]
            r = page.evaluate(js,args)
            r['pose_sha256'] = hashlib.sha256(r.pop('poses').encode()).hexdigest()
            return dict(r, move=list(move), phase=phase, on_stats=metrics(r['on']),
                        off_stats=metrics(r['off']))

        result = investigate(measure, plan)
        if follow:
            result.update(question="clock", trigger=fingerprint(prior))
        result['edge'] = browser.version
        browser.close()
        return result


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument('--follow', action='store_true')
    modes.add_argument('--chain', action='store_true',
                       help='Start with fresh mount pilots. Investigate clock only on a tie.')
    parser.add_argument('--verify', action='store_true',
                        help='Repeat in a new browser and require a matching record')
    parser.add_argument('--check-poses', action='store_true',
                        help='Also require exact saved pose hashes for same-platform replication')
    args = parser.parse_args()
    def execute():
        return chain(run) if args.chain else run(args.follow)

    record = execute()
    if args.verify:
        require(record == execute(), 'replay mismatch')
    if args.check_poses:
        for result in (record.values() if args.chain else [record]):
            verify_poses(result)
    print(json.dumps(record, indent=2, allow_nan=False))

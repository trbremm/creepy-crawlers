"""Pandora's check of the one material law (mendel/material_law.py) on Aster's live worker.

python -m pandora.material_law OUT          (LLMs off; the ring worker with Aster's core, as pandora/aster.py)
python -m pandora.material_law --cloud OUT  (the hypercloud's delayed loop: restoring sweep, erasing edge)
python -m pandora.material_law --quiet OUT  (silence and unanswered pushes with the loop below its edge, 0.8)
Predictions: log/2026-12-16/2227-one-material-law-for-heading-dents-and-aster-s.md,
             log/2026-12-16/2235-why-aster-s-seams-forget-in-silence-a-delayed.md
"""
import json, math, sys
from pathlib import Path
import numpy as np
from mendel import material_law as ML, seams
from .bolt_catalogue import recipe
from .seam_births import worker
from .births import birth
from .roam import ROOT

DIRS = range(0, 360, 45)
SPEEDS = (.03, .05, .07)


def vec(deg, speed=.05):
    a = math.radians(deg)
    return [round(speed*math.cos(a), 14), round(-speed*math.sin(a), 14)]


def frames(first, n, felt=(0., 0.), roll=None):
    """Samples with the motor loop connected: felt velocity and the delivered roll."""
    roll = list(felt) if roll is None else list(roll)
    return [dict(t=round(i/10, 10), light=0, velocity=list(felt),
                 ports=dict(velocity=list(felt), applied_roll=roll)) for i in range(first, first+n)]


def still(first, n):
    return [dict(t=round(i/10, 10), light=0, velocity=[0, 0], ports={}) for i in range(first, first+n)]


def heading_of(row):
    return (-math.degrees(row['heading'])) % 360


def gap(a, b):
    return abs((a-b+180) % 360-180)


def headings(call, B):
    """Prediction 1: sign-only transplants into a fresh brain, frozen, rings muted, 2 s still."""
    maps = [[]]+[r['reversed'] for r in json.loads((ROOT/'frankenbolt-dents/capacity.json').read_text())['rows'][::10]]
    blank = call(B, None, [])['state']
    out = []
    for rev in maps:
        s = np.ones(len(B['bonds'])); s[rev] = -1
        st = json.loads(json.dumps(blank)); st['seams']['sign'] = s.astype(int).tolist()
        rows = call(B, st, still(0, 20), freeze=True, rings=True)['rows']
        live, law = heading_of(rows[-1]), ML.heading(B, s)
        out.append(dict(reversed=len(rev), live=live, law=law, error=gap(live, law)))
    return out


def silence(call, B):
    """Prediction 2: dents from answered motion, then 10 minutes with the loop connected and still."""
    out = []
    for d in DIRS:
        st = call(B, None, still(0, 20))['state']
        st = call(B, st, frames(20, 40, vec(d)))['state']
        s0 = st['seams']['sign']
        r = call(B, st, frames(60, 6000))
        rows, end = r['rows'], r['state']['seams']
        out.append(dict(push=d, set=sum(x < 0 for x in s0), flips=sum(a != b for a, b in zip(s0, end['sign'])),
                        count=end['count']-st['seams']['count'],
                        closest=float(min(rr-abs(l) for rr, l in zip(end['resistance'], end['load']))),
                        drift=gap(heading_of(rows[0]), heading_of(rows[-1]))))
    return out


def unanswered(call, B, speeds=SPEEDS):
    """Predictions 3 and 4: the ball held while it pushes for 10 s, then 60 s still with the loop connected."""
    out = []
    for d in DIRS:
        for sp in speeds:
            roll = vec(d, sp)
            law = ML.law(B, roll=roll)
            drive = ML.self_drive(B, roll)
            st = call(B, None, still(0, 20))['state']
            signs, count = [st['seams']['sign']], st['seams']['count']
            for i in range(100):     # step by step to count each spring's turns
                st = call(B, st, frames(20+i, 1, roll=roll))['state']
                signs.append(st['seams']['sign'])
            S = np.array(signs)
            turns = (np.diff(S, axis=0) != 0).sum(0)
            after = call(B, st, frames(120, 600))['state']['seams']
            late = call(B, st, frames(120, 150))['state']['seams']
            buzz, lock = law['buzz'], law['lock']
            middle = [k for k in range(len(turns)) if k not in buzz and k not in lock]
            out.append(dict(push=d, speed=sp, buzz=len(buzz), lock=len(lock),
                            buzz_turning_3=int((turns[buzz] >= 3).sum()), buzz_min=int(turns[buzz].min()) if buzz else None,
                            lock_turned=int((turns[lock] > 0).sum()), middle=len(middle),
                            middle_turns=[int(turns[k]) for k in middle],
                            drive_vs_turns=float(np.corrcoef(drive, turns)[0, 1]),
                            flips_15_to_60s=int(after['count']-late['count'])))
            print(out[-1], flush=True)
    return out


RESTORING = (.2, .3, .45, .6, .8, 1., 1.3, 1.6, 1.9, 2.4)


def swing(call, B, st, first, n=300):
    """Step one tick at a time in connected silence: flips, turning springs, bend swing, period."""
    c0, bends, signs = st['seams']['count'], [], []
    for i in range(n):
        st = call(B, st, frames(first+i, 1))['state']
        bends.append(st['bend']); signs.append(st['seams']['sign'])
    b, S = np.array(bends)[n//2:], np.array(signs)
    x = b-b.mean(0)
    zero = [np.where(np.diff(np.sign(x[:, k])) != 0)[0] for k in range(x.shape[1])]
    periods = [2*np.diff(z).mean()*.1 for z in zero if len(z) > 3]
    return st, dict(flips=st['seams']['count']-c0, turning=int(((np.diff(S, axis=0) != 0).sum(0) > 0).sum()),
                    swing=float(np.ptp(b, 0).mean()), period=float(np.median(periods)) if periods else None)


def cloud(call, B0):
    """Restoring sweep: newborn silence, then a push at 90 and 270 deg answered for 4 s, then silence.
    After the swing measurement, 60 s more silence counts late flips."""
    out = []
    for g in RESTORING:
        B = json.loads(json.dumps(B0)); B['cloud']['restoring'] = g
        st = call(B, None, still(0, 20))['state']
        st, born = swing(call, B, st, 20)
        born['five_min_flips'] = call(B, st, frames(320, 3000))['state']['seams']['count']-st['seams']['count']
        row = dict(restoring=g, law=ML.cloud_loop(B), newborn=born, pushed=[])
        for d in (90, 270):
            st = call(B, None, still(0, 20))['state']
            st = call(B, st, frames(20, 40, vec(d)))['state']
            set_ = sum(x < 0 for x in st['seams']['sign'])
            st, sw = swing(call, B, st, 60)
            late = call(B, st, frames(360, 600))['state']['seams']['count']-st['seams']['count']
            row['pushed'].append(dict(push=d, set=set_, late_flips=late, **sw))
        out.append(row)
        print(g, {k: row['law'][k] for k in ('ratio_min', 'tau_c', 'stable')}, born, row['pushed'], flush=True)
    return out


def main(folder):
    folder = Path(folder); folder.mkdir(parents=True, exist_ok=False)
    core, B = recipe('aster')
    res = {}
    with worker(core) as call:
        res['newborn'] = heading_of(call(B, None, still(0, 20))['rows'][-1])
        res['headings'] = headings(call, B)
        print('headings max error', max(h['error'] for h in res['headings']), flush=True)
        res['silence'] = silence(call, B)
        print('silence', res['silence'], flush=True)
        res['unanswered'] = unanswered(call, B)
    res['law'] = dict(bar=ML.bar(B), resting_worst=float(ML.ring_worst(B, ('velocity', 'applied_roll')).max()),
                      newborn=ML.heading(B, np.ones(len(B['bonds']))))
    (folder/'results.json').write_text(json.dumps(res, indent=1, allow_nan=False), encoding='utf8')
    return res


def edge(call, B0, values=(1.6, 1.9, 2.1, 2.25, 2.4)):
    """Where the clock starts to erase: newborn, 40 s stepped silence; second half measured."""
    out = []
    for g in values:
        B = json.loads(json.dumps(B0)); B['cloud']['restoring'] = g
        st = call(B, None, still(0, 20))['state']; c0 = st['seams']['count']
        L, R, S, b = [], [], [], []
        for i in range(400):
            st = call(B, st, frames(20+i, 1))['state']; sm = st['seams']
            L.append(sm['load']); R.append(sm['resistance']); S.append(sm['sign']); b.append(st['bend'])
        L, R, S, b = (np.array(x)[200:] for x in (L, R, S, b))
        out.append(dict(restoring=g, flips=st['seams']['count']-c0, bend_swing=float(np.ptp(b, 0).mean()),
                        uneven_swing=float(np.ptp(b-b.mean(1, keepdims=True), 0).mean()),
                        load_swing=float(np.ptp(L, 0).mean()), peak_load=float(abs(L).max()),
                        resistance_min=float(R.min()), closest=float((R-S*L).min())))
        print(out[-1], flush=True)
    return out


def main_quiet(folder, restoring=.8):
    """Predictions 3-5 again with the cloud loop below its edge: does Aster's self-drive alone buzz and lock?"""
    folder = Path(folder); folder.mkdir(parents=True, exist_ok=True)
    core, B = recipe('aster')
    B = json.loads(json.dumps(B)); B['cloud']['restoring'] = restoring
    with worker(core) as call:
        res = dict(restoring=restoring, silence=silence(call, B), unanswered=unanswered(call, B, (.05,)))
    (folder/'quiet.json').write_text(json.dumps(res, indent=1, allow_nan=False), encoding='utf8')
    return res


def main_cloud(folder):
    folder = Path(folder); folder.mkdir(parents=True, exist_ok=True)
    core, B = recipe('aster')
    with worker(core) as call:
        res = dict(sweep=cloud(call, B), edge=edge(call, B))
    (folder/'cloud.json').write_text(json.dumps(res, indent=1, allow_nan=False), encoding='utf8')
    return res


if __name__ == '__main__':
    {'--cloud': main_cloud, '--quiet': main_quiet}.get(sys.argv[1], main)(sys.argv[-1])

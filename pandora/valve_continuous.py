"""Use the integrated reader by default. Pass --chorus for the pinned original."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha1
import importlib.util
import json
from pathlib import Path

import numpy as np
from mendel.branch_field import grow_relay, grow_question, question, relay
from .branch_school import train, PATHS, QUESTIONS

Q = tuple(QUESTIONS.values())


def load_chorus(root=None):
    if root is None:
        from . import valve_chorus
        return valve_chorus
    path = root / 'pandora/valve_chorus.py'
    raw = path.read_bytes().replace(b'\r\n', b'\n')
    if sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest() != '9a01539203ba6cd8d654f2b0cf016f80840f25b3':
        raise ValueError('Expected the Chorus reader from 6ab877af')
    spec = importlib.util.spec_from_file_location('pandora.valve_chorus', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def delay_table(chorus, net, fit, questions):
    offsets = defaultdict(Counter)
    for q in questions:
        net.field.settle(q, cut=True)
        replies, _, _ = chorus.replay(net, q, fit)
        for pair, _ in fit[1]:
            start = pair[0][1]
            for dt in range(33):
                for site in replies[start+dt]:
                    offsets[site][32-dt] += 1
    return {p: c.most_common(1)[0][0] for p, c in offsets.items()}


def replay(chorus, net, test, wait, phase, period):
    frames, requests = test
    def bias(t):
        return Q[(phase+(t//period if period else 0)) % len(Q)]
    y = np.zeros((len(frames), 2), int)
    for pair, _ in requests:
        for i, t, _ in pair:
            y[t+32, int(bias(t)[i]>0)] += 1
    pred = np.zeros_like(y)
    for t, frame in enumerate(frames):
        if not t or (period and t % period == 0):
            net.field.settle(bias(t), cut=True)
        for site, value in net.tick(frame).items():
            if site in wait and t+wait[site] < len(y):
                pred[t+wait[site], int(value>0)] += 1
    return chorus.score(y, pred, requests)


def assay(chorus, row):
    fit, test = (chorus.traffic(row, flag) for flag in (False, True))
    nets = {'broadcast': grow_relay(relay('valve'), row['ports'])}
    for mode in ('valve', 'all', 'flip', 'forward'):
        nets[mode] = grow_question(question(mode), row['ports'])
    for net in nets.values():
        train(row, net.field)
    base = nets['broadcast']
    wait = delay_table(chorus, base, fit, Q)
    counts = defaultdict(Counter)
    for i, q in enumerate(Q):
        own = delay_table(chorus, base, fit, [q])
        counts['original'].update(replay(chorus, base, test, own, i, 0))
        counts['static'].update(replay(chorus, base, test, wait, i, 0))
        for mode, net in nets.items():
            counts[mode].update(replay(chorus, net, test, wait, i, 4))
    return dict(seed=row['seed'], arms=counts)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--chorus', type=Path)
    parser.add_argument('--save', type=Path)
    args = parser.parse_args()
    chorus = load_chorus(args.chorus)
    rows = [assay(chorus,r) for r in json.loads(PATHS.read_bytes()) if r['seed'] >= 237]
    for k in rows[0]['arms']:
        t = sum((r['arms'][k] for r in rows),Counter())
        print(k, round(2*t['hit']/(2*t['hit']+t['missed']+t['extra']),5), dict(t))
    if args.save:
        args.save.write_text('[\n'+',\n'.join(map(json.dumps,rows))+'\n]\n',encoding='utf8')

"""Paired interventions on the frozen priority school. No behavioral controller."""
from collections import Counter
import json
from pathlib import Path
import random

from . import priority_school as school

ROOT = Path(__file__).parent / 'results' / 'valves'
ARMS = ('clean', 'invert', 'restore_switch', 'restore_emission', 'pause')


class Probe:
    """Supply the same extra empty tick at launch or within the walk."""
    def __init__(self, net, arm, case):
        self.net, self.field, self.arm = net, net.field, arm
        self.bg, self.gap = case[2], case[5]
        self.t = 0
        self.follower = case[7]
        self.first_sites = None

    def sense(self, background):
        self.net.sense(background ^ (self.arm in ('invert', 'restore_switch', 'restore_emission')))
        if self.arm != 'pause':
            assert not self.net.tick(())

    def tick(self, active):
        if self.arm == 'restore_switch' and self.t == self.gap:
            self.net.sense(self.bg)
        events = self.net.tick(active)
        if events and self.first_sites is None:
            j = self.t - self.gap
            self.first_sites = (0 <= j < len(self.follower) and
                                set(events) == {self.follower[j]})
        self.t += 1
        if events and self.arm == 'restore_emission':
            self.net.sense(self.bg)
        if self.arm == 'pause' and self.t == self.gap:
            assert not self.net.tick(())
        return events


def classify(case, world, delivered, waves):
    i, j, _, old, new = case[:5]
    finish = school.finish(case, world)
    want = old[i] if finish else new[i]
    group = 'same' if old[i] == new[i] else ('finish' if finish else 'switch')
    if len(delivered) != sum(map(len, waves)):
        label = 'shared'
    elif any(len(w) > 1 for w in waves):
        label = 'extra'
    elif not all(waves):
        label = 'missing'
    elif waves[1] != [new[j]]:
        label = 'follower_wrong'
    else:
        label = 'exact' if waves[0] == [want] else 'first_wrong'
    return group, label


def measure(row, reference):
    rng = random.Random(90000 + row['seed'])
    world = [0, 0, 1, 1]
    rng.shuffle(world)
    net = school.grow_priority(school.priority(), row['ports'])
    school.train(row, net.field)
    school.experience(net, school.trials(row, 1), world)
    frozen = net.checkpoint()
    counts = {a: Counter() for a in ARMS}
    transitions = Counter()
    for case in school.trials(row, 0):
        labels = {}
        for arm in ARMS:
            probe = Probe(net, arm, case)
            out, waves = school.present(probe, case)
            if arm == 'restore_emission':
                follower_first = probe.first_sites
            net.consequence(0)
            group, label = classify(case, world, out, waves)
            counts[arm][group + '.' + label] += 1
            labels[arm] = label
        if group != 'same' and labels['clean'] == 'exact' and labels['invert'] == 'first_wrong':
            transitions['clean_to_first_wrong'] += 1
            transitions['follower_alone_first'] += int(follower_first)
            if labels['restore_emission'] == 'exact':
                assert follower_first
            for arm in ('restore_switch', 'restore_emission'):
                transitions[arm] += int(labels[arm] == 'exact')
    net.sense(frozen['background'])
    assert net.checkpoint() == frozen
    for arm, ref in [('clean', 'learned'), ('invert', 'swap')]:
        for group in ('same', 'finish', 'switch'):
            assert counts[arm][group + '.exact'] == reference[ref].get(group, 0)
    return dict(seed=row['seed'], arms=counts, transitions=transitions)


if __name__ == '__main__':
    refs = {r['seed']: r['arms'] for r in json.loads((ROOT/'priority-first.json').read_bytes())}
    rows = [measure(r, refs[r['seed']]) for r in json.loads(school.PATHS.read_bytes())
            if r['seed'] in refs]
    assert len(rows) == len(refs) == 24
    for a in ARMS:
        print(a, sum((r['arms'][a] for r in rows), Counter()))
    print(sum((r['transitions'] for r in rows), Counter()))
    (ROOT/'executive-transfer.json').write_text(json.dumps(rows, indent=2)+'\n', encoding='utf8')

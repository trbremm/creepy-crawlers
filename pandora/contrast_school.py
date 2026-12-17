"""Check an operation-preserving reduction of the original priority port."""
import json
from pathlib import Path
import random

from mendel.branch_field import contrast, grow_priority, priority
from .priority_school import PATHS, exam, experience, train, trials

DEST = Path(__file__).resolve().parents[1]/'pandora/results/valves'


class Pair:
    """Observer only. The original supplies the environment's reply."""
    def __init__(self,row):
        self.a, self.b = [grow_priority(card,row['ports']) for card in (priority(),contrast())]
        for net in (self.a,self.b):
            train(row,net.field)
        self.field = self
        self.background = 0
        self.ticks = self.errors = 0
        self.peak = 0.

    def settle(self,q,cut):
        for net in (self.a,self.b):
            net.field.settle(q,cut=cut)

    def sense(self,bg):
        self.background = bg
        self.a.sense(bg)
        self.b.sense(bg)

    def compare(self, a, b):
        if a.keys() != b.keys():
            raise AssertionError('Different addresses')
        for k,(x,y) in a.items():
            self.peak = max(self.peak,abs(x-y-b[k][0]))

    def tick(self, active):
        left = self.a.tick(active)
        right = self.b.tick(active)
        self.errors += int(left != right)
        self.ticks += 1
        self.compare(self.a.tags,self.b.tags)
        return left

    def consequence(self,pulse):
        self.a.consequence(pulse)
        self.b.consequence(pulse)
        self.compare(self.a.weights,self.b.weights)


def assay(row):
    pair = Pair(row)
    world = [0,0,1,1]
    random.Random(90000+row['seed']).shuffle(world)
    test = trials(row,0)
    scores = {}
    for epoch,name in [(1,'learned'),(2,'relearned')]:
        experience(pair,trials(row,epoch),world)
        scores[name] = exam(pair,test,world)
        if epoch == 1:
            scores['swap'] = exam(pair,test,world,True)
        world = [1-v for v in world]
    return dict(seed=row['seed'],ticks=pair.ticks,errors=pair.errors,
                peak=pair.peak,addresses=len(pair.b.weights),scores=scores)


def run():
    return [assay(row) for row in json.loads(PATHS.read_bytes())
            if row['seed'] in (189,214,237,259)]


if __name__ == '__main__':
    rows = run()
    print([(r['seed'],r['ticks'],r['errors'],r['peak']) for r in rows])
    (DEST/'contrast.json').write_text(json.dumps(rows,indent=2)+'\n',encoding='utf8')
